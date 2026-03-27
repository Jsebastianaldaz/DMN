"""
Cloud Function: triage_classifier
Trigger : HTTP POST  (wrap with Eventarc / BigQuery CDC as needed)
Input   : JSON body  { "id": "<row_id>", "descripcion": "...", "impacto_declarado": "..." }
Output  : JSON       { "score_ia": 87, "categoria_ia": "Critico", "reasoning": "..." }
Side-effect: Updates the BigQuery row with score_ia, categoria_ia, and metadata.
"""

from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Any

import functions_framework
import vertexai
from google.cloud import bigquery
from vertexai.generative_models import GenerationConfig, GenerativeModel

import config

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# System Prompt – optimised for classification + scoring
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """
Eres el motor de triage inteligente de un equipo de tecnología empresarial.
Tu misión es analizar solicitudes de backlog y producir una clasificación y un
score de prioridad de forma objetiva, reproducible y justificada.

## Criterios de clasificación

| Categoría    | Definición                                                                           |
|--------------|--------------------------------------------------------------------------------------|
| Critico      | Afecta sistemas productivos, genera riesgo de seguridad, compliance o pérdida de ingresos activa. Requiere atención de Engineering vía Jira. |
| Iniciativa   | Mejora o nueva capacidad de negocio sin impacto operativo inmediato. Ingresa al Looker de Product Owners para roadmap. |

## Criterios de scoring (1 – 100)

Calcula un score entero ponderado así:

| Dimensión                 | Peso | Guía de evaluación                                                         |
|---------------------------|------|-----------------------------------------------------------------------------|
| Riesgo de Seguridad       | 40 % | ¿Expone datos, viola compliance (GDPR/PCI/SOX), permite acceso no autorizado? |
| Latencia / SLA de APIs    | 30 % | ¿Afecta tiempos de respuesta de APIs críticas o contratos SLA con clientes? |
| Alineación con OKRs       | 30 % | ¿Contribuye directamente a OKRs activos del quarter? ¿Bloquea KRs clave?   |

Score final = (seg × 40 + lat × 30 + okr × 30) / 100
donde cada sub-score va de 1 a 100.

## Reglas de negocio

- Si score_ia ≥ 80  → siempre categorizar como "Critico" (override).
- Si el texto menciona palabras clave de seguridad crítica (breach, vulnerability,
  CVE, data leak, ransomware, zero-day) → score mínimo 85 y categoría "Critico".
- Sé conservador: ante la duda, sube el score.

## Formato de respuesta (JSON estricto, sin markdown)

{
  "score_ia": <integer 1-100>,
  "categoria_ia": "<Iniciativa|Critico>",
  "sub_scores": {
    "riesgo_seguridad": <integer 1-100>,
    "latencia_apis": <integer 1-100>,
    "alineacion_okrs": <integer 1-100>
  },
  "reasoning": "<2-4 oraciones que justifiquen el score y la categoría>",
  "alertas": ["<alerta opcional si aplica>"]
}
"""


# ---------------------------------------------------------------------------
# Vertex AI helpers
# ---------------------------------------------------------------------------

def _init_vertex() -> None:
    vertexai.init(project=config.GCP_PROJECT, location=config.GCP_LOCATION)


def classify_item(descripcion: str, impacto_declarado: str) -> dict[str, Any]:
    """Call Gemini and return parsed triage result."""
    _init_vertex()

    model = GenerativeModel(
        model_name=config.GEMINI_MODEL,
        system_instruction=SYSTEM_PROMPT,
    )

    user_message = (
        f"**Descripción del ítem de backlog:**\n{descripcion}\n\n"
        f"**Impacto declarado por el owner:**\n{impacto_declarado}"
    )

    response = model.generate_content(
        user_message,
        generation_config=GenerationConfig(
            temperature=0.2,       # low temp for deterministic scoring
            max_output_tokens=512,
            response_mime_type="application/json",
        ),
    )

    raw_text = response.text.strip()
    result: dict[str, Any] = json.loads(raw_text)

    # Enforce business rules server-side as a safety net
    score = int(result.get("score_ia", 0))
    if score >= 80 and result.get("categoria_ia") != "Critico":
        result["categoria_ia"] = "Critico"
        result.setdefault("alertas", []).append(
            "Categoría promovida a Critico por score ≥ 80 (regla de negocio)."
        )

    return result


# ---------------------------------------------------------------------------
# BigQuery helpers
# ---------------------------------------------------------------------------

def _bq_client() -> bigquery.Client:
    return bigquery.Client(project=config.GCP_PROJECT)


def upsert_triage_result(row_id: str, triage: dict[str, Any]) -> None:
    """Update score_ia, categoria_ia, and metadata for an existing row."""
    client = _bq_client()
    table_ref = f"{config.GCP_PROJECT}.{config.BQ_DATASET}.{config.BQ_TABLE}"

    query = f"""
        UPDATE `{table_ref}`
        SET
            score_ia     = @score_ia,
            categoria_ia = @categoria_ia,
            metadata     = JSON '{json.dumps(triage)}'
        WHERE id = @row_id
    """

    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("score_ia",     "FLOAT64", float(triage["score_ia"])),
            bigquery.ScalarQueryParameter("categoria_ia", "STRING",  triage["categoria_ia"]),
            bigquery.ScalarQueryParameter("row_id",       "STRING",  row_id),
        ]
    )

    client.query(query, job_config=job_config).result()
    log.info("BQ updated: id=%s score=%s categoria=%s", row_id, triage["score_ia"], triage["categoria_ia"])


def insert_new_row(payload: dict[str, Any]) -> str:
    """Insert a brand-new backlog item and return its id."""
    client = _bq_client()
    table_ref = f"{config.GCP_PROJECT}.{config.BQ_DATASET}.{config.BQ_TABLE}"

    row_id = str(uuid.uuid4())
    rows = [{
        "id":                row_id,
        "timestamp":         datetime.now(timezone.utc).isoformat(),
        "owner":             payload.get("owner", "unknown"),
        "area":              payload.get("area", "unknown"),
        "descripcion":       payload["descripcion"],
        "impacto_declarado": payload["impacto_declarado"],
    }]

    errors = client.insert_rows_json(table_ref, rows)
    if errors:
        raise RuntimeError(f"BQ insert errors: {errors}")

    log.info("BQ inserted new row id=%s", row_id)
    return row_id


# ---------------------------------------------------------------------------
# Cloud Function entry point
# ---------------------------------------------------------------------------

@functions_framework.http
def triage_classifier(request):
    """
    HTTP entry point.

    Body (JSON):
      Required: descripcion, impacto_declarado
      Optional: id (existing row), owner, area

    If 'id' is provided  → classify + UPDATE existing row.
    If 'id' is missing   → INSERT new row, then classify + UPDATE.
    """
    if request.method != "POST":
        return ({"error": "Only POST is accepted"}, 405)

    try:
        body: dict[str, Any] = request.get_json(force=True) or {}
    except Exception:
        return ({"error": "Invalid JSON body"}, 400)

    descripcion = (body.get("descripcion") or "").strip()
    impacto     = (body.get("impacto_declarado") or "").strip()

    if not descripcion or not impacto:
        return ({"error": "'descripcion' and 'impacto_declarado' are required"}, 422)

    # Resolve row id
    row_id = (body.get("id") or "").strip()
    if not row_id:
        row_id = insert_new_row(body)

    # Classify with Gemini
    try:
        triage = classify_item(descripcion, impacto)
    except Exception as exc:
        log.exception("Vertex AI call failed")
        return ({"error": f"AI classification failed: {exc}"}, 500)

    # Persist result
    try:
        upsert_triage_result(row_id, triage)
    except Exception as exc:
        log.exception("BigQuery update failed")
        return ({"error": f"BQ update failed: {exc}"}, 500)

    return ({
        "id":          row_id,
        "score_ia":    triage["score_ia"],
        "categoria_ia": triage["categoria_ia"],
        "reasoning":   triage.get("reasoning"),
        "sub_scores":  triage.get("sub_scores"),
        "alertas":     triage.get("alertas", []),
    }, 200)
