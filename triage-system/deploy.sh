#!/usr/bin/env bash
# deploy.sh – Build & deploy both Cloud Functions to GCP
# Usage: GCP_PROJECT=my-project BQ_DATASET=triage_ds ./deploy.sh

set -euo pipefail

: "${GCP_PROJECT:?Set GCP_PROJECT}"
: "${BQ_DATASET:?Set BQ_DATASET}"
LOCATION="${GCP_LOCATION:-us-central1}"

echo "==> Deploying triage-classifier Cloud Function..."
gcloud functions deploy triage-classifier \
  --gen2 \
  --runtime=python312 \
  --region="$LOCATION" \
  --source=cloud_function/ \
  --entry-point=triage_classifier \
  --trigger-http \
  --allow-unauthenticated=false \
  --set-env-vars "GCP_PROJECT=$GCP_PROJECT,BQ_DATASET=$BQ_DATASET,GCP_LOCATION=$LOCATION" \
  --memory=512MB \
  --timeout=120s \
  --project="$GCP_PROJECT"

echo "==> Deploying jira-weekly-sync Cloud Function..."
gcloud functions deploy jira-weekly-sync \
  --gen2 \
  --runtime=python312 \
  --region="$LOCATION" \
  --source=jira_automation/ \
  --entry-point=jira_weekly_sync \
  --trigger-http \
  --allow-unauthenticated=false \
  --set-env-vars "GCP_PROJECT=$GCP_PROJECT,BQ_DATASET=$BQ_DATASET,JIRA_BASE_URL=${JIRA_BASE_URL:-},JIRA_EMAIL=${JIRA_EMAIL:-},JIRA_PROJECT=${JIRA_PROJECT:-ENG}" \
  --set-secrets "JIRA_API_TOKEN=jira-api-token:latest" \
  --memory=256MB \
  --timeout=300s \
  --project="$GCP_PROJECT"

echo "==> Creating Cloud Scheduler job..."
JIRA_FN_URL=$(gcloud functions describe jira-weekly-sync \
  --gen2 --region="$LOCATION" --project="$GCP_PROJECT" \
  --format='value(serviceConfig.uri)')

gcloud scheduler jobs create http jira-weekly-sync \
  --location="$LOCATION" \
  --schedule="0 8 * * 1" \
  --uri="$JIRA_FN_URL" \
  --message-body='{}' \
  --oidc-service-account-email="triage-fn-sa@$GCP_PROJECT.iam.gserviceaccount.com" \
  --project="$GCP_PROJECT" \
  2>/dev/null || echo "Scheduler job already exists – skipping."

echo "==> Done."
