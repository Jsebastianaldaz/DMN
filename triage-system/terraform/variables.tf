variable "gcp_project"  { type = string }
variable "gcp_location" { type = string; default = "us-central1" }
variable "bq_dataset"   { type = string; default = "triage_ds" }
