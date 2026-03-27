"""
Jira Automation – Cloud Scheduler job (weekly)
------------------------------------------------
1. Queries BigQuery for Critico items with score_ia > SCORE_THRESHOLD
   that do NOT yet have a jira_ticket_id.
2. Creates a Jira issue for each one.
3. Writes the returned Jira ticket ID back to BigQuery.

Deployment: Cloud Run Job or Cloud Function (HTTP) triggered by Cloud Scheduler.
Schedule:   0 8 * * 1   (every Monday at 08:00 UTC)
"""

from __future__ import annotations

import json
import logging
import os
import sys
from typing import Any

import requests
from google.cloud import bigquery

import config

logging.basicConfig(level=logging.INFO, stream=sys.stdout)
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# BigQuery helpers
# ---------------------------------------------------------------------------

def fetch_pending_criticals() -> list[dict[str, Any]]:
    """Return Critico rows with score > threshold and no Jira ticket."""
    client = bigquery.Client(project=config.GCP_PROJECT)
    table  = f"{config.GCP_PROJECT}.{config.BQ_DATASET}.{config.BQ_TABLE}"

    query = f"""
        SELECT
            id,
            owner,
            area,
            descripcion,
            impacto_declarado,
            score_ia,
            categoria_ia
        FROM `{table}`
        WHERE
            categoria_ia    = 'Critico'
            AND score_ia    > @threshold
            AND jira_ticket_id IS NULL
        ORDER BY score_ia DESC
    """

    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("threshold", "FLOAT64", float(config.SCORE_THRESHOLD))
        ]
    )

    rows = client.query(query, job_config=job_config).result()
    result = [dict(row) for row in rows]
    log.info("Pending criticals found: %d", len(result))
    return result


def write_jira_ticket_id(row_id: str, ticket_id: str) -> None:
    """Update jira_ticket_id for a given row."""
    client = bigquery.Client(project=config.GCP_PROJECT)
    table  = f"{config.GCP_PROJECT}.{config.BQ_DATASET}.{config.BQ_TABLE}"

    query = f"""
        UPDATE `{table}`
        SET jira_ticket_id = @ticket_id
        WHERE id = @row_id
    """

    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("ticket_id", "STRING", ticket_id),
            bigquery.ScalarQueryParameter("row_id",    "STRING", row_id),
        ]
    )

    client.query(query, job_config=job_config).result()
    log.info("BQ updated jira_ticket_id=%s for row id=%s", ticket_id, row_id)


# ---------------------------------------------------------------------------
# Jira helpers
# ---------------------------------------------------------------------------

def _jira_auth() -> tuple[str, str]:
    return (config.JIRA_EMAIL, config.JIRA_API_TOKEN)


def _jira_headers() -> dict[str, str]:
    return {
        "Accept":       "application/json",
        "Content-Type": "application/json",
    }


def create_jira_issue(row: dict[str, Any]) -> str:
    """
    Create a Jira issue and return its key (e.g. 'ENG-123').
    Raises requests.HTTPError on failure.
    """
    url = f"{config.JIRA_BASE_URL}/rest/api/3/issue"

    description_adf = {
        "type":    "doc",
        "version": 1,
        "content": [
            {
                "type":    "heading",
                "attrs":   {"level": 3},
                "content": [{"type": "text", "text": "Descripción"}],
            },
            {
                "type":    "paragraph",
                "content": [{"type": "text", "text": row["descripcion"]}],
            },
            {
                "type":    "heading",
                "attrs":   {"level": 3},
                "content": [{"type": "text", "text": "Impacto declarado"}],
            },
            {
                "type":    "paragraph",
                "content": [{"type": "text", "text": row["impacto_declarado"]}],
            },
            {
                "type":    "heading",
                "attrs":   {"level": 3},
                "content": [{"type": "text", "text": "Metadata de IA"}],
            },
            {
                "type":    "paragraph",
                "content": [
                    {"type": "text", "text": f"Score IA: {row['score_ia']} | Área: {row['area']} | Owner: {row['owner']}"}
                ],
            },
        ],
    }

    payload = {
        "fields": {
            "project":     {"key": config.JIRA_PROJECT},
            "summary":     f"[TRIAGE-CRITICO] {row['descripcion'][:100]}",
            "description": description_adf,
            "issuetype":   {"name": config.JIRA_ISSUE_TYPE},
            "priority":    {"name": "High" if row["score_ia"] >= 90 else "Medium"},
            "labels":      ["triage-ia", f"area-{row['area'].lower()}", f"score-{int(row['score_ia'])}"],
        }
    }

    resp = requests.post(
        url,
        auth=_jira_auth(),
        headers=_jira_headers(),
        json=payload,
        timeout=15,
    )
    resp.raise_for_status()
    ticket_key: str = resp.json()["key"]
    log.info("Jira ticket created: %s for row id=%s", ticket_key, row["id"])
    return ticket_key


# ---------------------------------------------------------------------------
# Main entry point (Cloud Run Job / Cloud Function HTTP)
# ---------------------------------------------------------------------------

def run() -> dict[str, Any]:
    pending  = fetch_pending_criticals()
    created  = []
    failed   = []

    for row in pending:
        try:
            ticket_key = create_jira_issue(row)
            write_jira_ticket_id(row["id"], ticket_key)
            created.append({"id": row["id"], "jira_ticket_id": ticket_key})
        except Exception as exc:
            log.exception("Failed to process row id=%s", row["id"])
            failed.append({"id": row["id"], "error": str(exc)})

    summary = {
        "processed": len(pending),
        "created":   len(created),
        "failed":    len(failed),
        "tickets":   created,
        "errors":    failed,
    }
    log.info("Summary: %s", json.dumps(summary))
    return summary


# Cloud Function HTTP entrypoint
def jira_weekly_sync(request=None):  # noqa: ARG001
    result = run()
    return (result, 200)


# Local / Cloud Run Job entrypoint
if __name__ == "__main__":
    summary = run()
    print(json.dumps(summary, indent=2))
    sys.exit(1 if summary["failed"] else 0)
