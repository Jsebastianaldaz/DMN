-- ============================================================
-- BigQuery: Tabla backlog_prioritization
-- Dataset: <YOUR_DATASET>   Project: <YOUR_PROJECT>
-- ============================================================

CREATE TABLE IF NOT EXISTS `<YOUR_PROJECT>.<YOUR_DATASET>.backlog_prioritization`
(
  id                STRING    NOT NULL OPTIONS (description = 'UUID generado al insertar'),
  timestamp         TIMESTAMP NOT NULL OPTIONS (description = 'Momento de ingesta'),
  owner             STRING    NOT NULL OPTIONS (description = 'Responsable del ítem'),
  area              STRING    NOT NULL OPTIONS (description = 'Data | Cyber | Infra | Product'),
  descripcion       STRING    NOT NULL OPTIONS (description = 'Descripción libre del problema/iniciativa'),
  impacto_declarado STRING    NOT NULL OPTIONS (description = 'Impacto declarado por el owner'),
  score_ia          FLOAT64            OPTIONS (description = 'Score 1-100 asignado por Gemini'),
  categoria_ia      STRING             OPTIONS (description = 'Iniciativa | Critico'),
  jira_ticket_id    STRING             OPTIONS (description = 'ID del ticket Jira creado (ej: ENG-123)'),
  metadata          JSON               OPTIONS (description = 'Payload completo de respuesta de Vertex AI')
)
PARTITION BY DATE(timestamp)
CLUSTER BY area, categoria_ia
OPTIONS (
  description = 'Backlog de priorización inteligente con scoring de Vertex AI'
);
