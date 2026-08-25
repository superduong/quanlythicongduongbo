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
SQL_INSTANCE="${SQL_INSTANCE:-rcpm-postgres}"
REDIS_INSTANCE="${REDIS_INSTANCE:-rcpm-redis}"
VPC_CONNECTOR="${VPC_CONNECTOR:-rcpm-serverless}"
DELETE_REDIS="${DELETE_REDIS:-0}"
DELETE_VPC_CONNECTOR="${DELETE_VPC_CONNECTOR:-${DELETE_REDIS}}"

gcloud config set project "${PROJECT_ID}" >/dev/null

echo "Pausing demo infrastructure in ${PROJECT_ID}/${REGION}..."

echo "Setting Cloud Run services to min=0, max=1."
for service in frontend api-gateway auth-service boq-service worklog-service inventory-service ai-service analytics-service; do
  if gcloud run services describe "${service}" --region="${REGION}" >/dev/null 2>&1; then
    gcloud run services update "${service}" \
      --region="${REGION}" \
      --min-instances=0 \
      --max-instances=1 >/dev/null
    echo "  - ${service}: min=0 max=1"
  fi
done

echo "Stopping Cloud SQL instance ${SQL_INSTANCE}."
if gcloud sql instances describe "${SQL_INSTANCE}" >/dev/null 2>&1; then
  gcloud sql instances patch "${SQL_INSTANCE}" \
    --activation-policy=NEVER \
    --quiet >/dev/null
  echo "  - ${SQL_INSTANCE}: stopped"
else
  echo "  - ${SQL_INSTANCE}: not found"
fi

if [ "${DELETE_REDIS}" = "1" ]; then
  echo "Deleting Memorystore Redis ${REDIS_INSTANCE}."
  if gcloud redis instances describe "${REDIS_INSTANCE}" --region="${REGION}" >/dev/null 2>&1; then
    gcloud redis instances delete "${REDIS_INSTANCE}" \
      --region="${REGION}" \
      --quiet
    echo "  - ${REDIS_INSTANCE}: deleted"
  else
    echo "  - ${REDIS_INSTANCE}: not found"
  fi
else
  echo "Keeping Redis. Set DELETE_REDIS=1 to delete it for deeper savings."
fi

if [ "${DELETE_VPC_CONNECTOR}" = "1" ]; then
  echo "Deleting VPC connector ${VPC_CONNECTOR}."
  if gcloud compute networks vpc-access connectors describe "${VPC_CONNECTOR}" --region="${REGION}" >/dev/null 2>&1; then
    gcloud compute networks vpc-access connectors delete "${VPC_CONNECTOR}" \
      --region="${REGION}" \
      --quiet
    echo "  - ${VPC_CONNECTOR}: deleted"
  else
    echo "  - ${VPC_CONNECTOR}: not found"
  fi
else
  echo "Keeping VPC connector. Set DELETE_VPC_CONNECTOR=1 to delete it."
fi

echo "Pause complete."
echo "Cloud SQL is stopped, so login/database-backed features will not work until resume."
