resource "google_bigquery_dataset" "triage" {
  dataset_id  = var.bq_dataset
  project     = var.gcp_project
  location    = var.gcp_location
  description = "Dataset for Intelligent Triage system"
}

resource "google_bigquery_table" "backlog_prioritization" {
  dataset_id          = google_bigquery_dataset.triage.dataset_id
  table_id            = "backlog_prioritization"
  project             = var.gcp_project
  deletion_protection = true
  description         = "Backlog de priorización inteligente con scoring de Vertex AI"

  time_partitioning {
    type  = "DAY"
    field = "timestamp"
  }

  clustering = ["area", "categoria_ia"]

  schema = jsonencode([
    { name = "id",                type = "STRING",    mode = "REQUIRED", description = "UUID generado al insertar" },
    { name = "timestamp",         type = "TIMESTAMP", mode = "REQUIRED", description = "Momento de ingesta" },
    { name = "owner",             type = "STRING",    mode = "REQUIRED", description = "Responsable del ítem" },
    { name = "area",              type = "STRING",    mode = "REQUIRED", description = "Data | Cyber | Infra | Product" },
    { name = "descripcion",       type = "STRING",    mode = "REQUIRED", description = "Descripción libre del problema/iniciativa" },
    { name = "impacto_declarado", type = "STRING",    mode = "REQUIRED", description = "Impacto declarado por el owner" },
    { name = "score_ia",          type = "FLOAT64",   mode = "NULLABLE", description = "Score 1-100 asignado por Gemini" },
    { name = "categoria_ia",      type = "STRING",    mode = "NULLABLE", description = "Iniciativa | Critico" },
    { name = "jira_ticket_id",    type = "STRING",    mode = "NULLABLE", description = "ID del ticket Jira creado (ej: ENG-123)" },
    { name = "metadata",          type = "JSON",      mode = "NULLABLE", description = "Payload completo de respuesta de Vertex AI" }
  ])
}
