terraform {
  required_version = ">= 1.6"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.gcp_project
  region  = var.gcp_location
}

# Cloud Function v2 – triage_classifier
resource "google_cloudfunctions2_function" "triage_classifier" {
  name     = "triage-classifier"
  project  = var.gcp_project
  location = var.gcp_location

  build_config {
    runtime     = "python312"
    entry_point = "triage_classifier"
    source {
      storage_source {
        bucket = google_storage_bucket.fn_source.name
        object = google_storage_bucket_object.cf_zip.name
      }
    }
  }

  service_config {
    min_instance_count    = 0
    max_instance_count    = 10
    timeout_seconds       = 120
    available_memory      = "512Mi"
    service_account_email = google_service_account.triage_fn_sa.email

    environment_variables = {
      GCP_PROJECT  = var.gcp_project
      GCP_LOCATION = var.gcp_location
      BQ_DATASET   = var.bq_dataset
      GEMINI_MODEL = "gemini-1.5-pro-002"
    }
  }
}

# Cloud Scheduler – Jira weekly sync
resource "google_cloud_scheduler_job" "jira_weekly" {
  name      = "jira-weekly-sync"
  project   = var.gcp_project
  region    = var.gcp_location
  schedule  = "0 8 * * 1"   # Every Monday 08:00 UTC
  time_zone = "UTC"

  http_target {
    uri         = google_cloudfunctions2_function.jira_weekly_sync.url
    http_method = "POST"
    body        = base64encode("{}")

    oidc_token {
      service_account_email = google_service_account.triage_fn_sa.email
    }
  }
}

# Service Account
resource "google_service_account" "triage_fn_sa" {
  account_id   = "triage-fn-sa"
  display_name = "Triage Cloud Functions SA"
  project      = var.gcp_project
}

resource "google_project_iam_member" "bq_editor" {
  project = var.gcp_project
  role    = "roles/bigquery.dataEditor"
  member  = "serviceAccount:${google_service_account.triage_fn_sa.email}"
}

resource "google_project_iam_member" "vertex_user" {
  project = var.gcp_project
  role    = "roles/aiplatform.user"
  member  = "serviceAccount:${google_service_account.triage_fn_sa.email}"
}

# Source bucket (placeholder – replace with your CI/CD upload)
resource "google_storage_bucket" "fn_source" {
  name                        = "${var.gcp_project}-triage-fn-source"
  project                     = var.gcp_project
  location                    = var.gcp_location
  uniform_bucket_level_access = true
  force_destroy               = false
}

resource "google_storage_bucket_object" "cf_zip" {
  name   = "cloud_function.zip"
  bucket = google_storage_bucket.fn_source.name
  source = "../cloud_function_bundle.zip"  # built by deploy.sh
}
