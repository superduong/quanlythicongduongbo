#!/usr/bin/env bash
set -euo pipefail

if [ -f ".env.gcp" ]; then
  set -a
  # shellcheck disable=SC1091
  . ".env.gcp"
  set +a
fi

: "${PROJECT_ID:?Set PROJECT_ID or create .env.gcp from infrastructure/gcp/env.example}"

REGION="${REGION:-asia-southeast1}"
SERVICE_PREFIX="${SERVICE_PREFIX:-rcpm}"
SQL_INSTANCE="${SQL_INSTANCE:-rcpm-postgres}"
SQL_DATABASE="${SQL_DATABASE:-road_construction_pm}"
GCS_BUCKET_BOQ="${GCS_BUCKET_BOQ:-${PROJECT_ID}-${SERVICE_PREFIX}-boq-files}"
SCHEMA_FILE="${SCHEMA_FILE:-database/schema.sql}"
SCHEMA_OBJECT="cloudsql-imports/schema-$(date +%Y%m%d%H%M%S).sql"

gcloud config set project "${PROJECT_ID}" >/dev/null

if [ ! -f "${SCHEMA_FILE}" ]; then
  echo "Schema file not found: ${SCHEMA_FILE}" >&2
  exit 1
fi

CLOUD_SQL_SA="$(gcloud sql instances describe "${SQL_INSTANCE}" --format="value(serviceAccountEmailAddress)")"
gcloud storage cp "${SCHEMA_FILE}" "gs://${GCS_BUCKET_BOQ}/${SCHEMA_OBJECT}"
gcloud storage buckets add-iam-policy-binding "gs://${GCS_BUCKET_BOQ}" \
  --member="serviceAccount:${CLOUD_SQL_SA}" \
  --role="roles/storage.objectViewer" >/dev/null

gcloud sql import sql "${SQL_INSTANCE}" "gs://${GCS_BUCKET_BOQ}/${SCHEMA_OBJECT}" \
  --database="${SQL_DATABASE}" \
  --quiet

echo "Imported ${SCHEMA_FILE} into ${SQL_INSTANCE}/${SQL_DATABASE}."
