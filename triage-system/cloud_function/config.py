import os

GCP_PROJECT       = os.environ["GCP_PROJECT"]          # e.g. "my-project-id"
GCP_LOCATION      = os.environ.get("GCP_LOCATION", "us-central1")
BQ_DATASET        = os.environ["BQ_DATASET"]           # e.g. "triage_ds"
BQ_TABLE          = os.environ.get("BQ_TABLE", "backlog_prioritization")
GEMINI_MODEL      = os.environ.get("GEMINI_MODEL", "gemini-1.5-pro-002")
