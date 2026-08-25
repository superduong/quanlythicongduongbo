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
REDIS_INSTANCE="${REDIS_INSTANCE:-rcpm-redis}"
VPC_CONNECTOR="${VPC_CONNECTOR:-rcpm-serverless}"
VPC_CONNECTOR_RANGE="${VPC_CONNECTOR_RANGE:-10.8.0.0/28}"
RUN_DEPLOY="${RUN_DEPLOY:-1}"

gcloud config set project "${PROJECT_ID}" >/dev/null

put_secret() {
  local name="$1"
  local value="$2"
  if gcloud secrets describe "${name}" >/dev/null 2>&1; then
    printf "%s" "${value}" | gcloud secrets versions add "${name}" --data-file=- >/dev/null
  else
    printf "%s" "${value}" | gcloud secrets create "${name}" \
      --replication-policy=automatic \
      --data-file=- >/dev/null
  fi
}

echo "Resuming demo infrastructure in ${PROJECT_ID}/${REGION}..."

echo "Starting Cloud SQL instance ${SQL_INSTANCE}."
if gcloud sql instances describe "${SQL_INSTANCE}" >/dev/null 2>&1; then
  gcloud sql instances patch "${SQL_INSTANCE}" \
    --activation-policy=ALWAYS \
    --quiet >/dev/null
  echo "  - ${SQL_INSTANCE}: starting/runnable"
else
  echo "  - ${SQL_INSTANCE}: not found. Run ./scripts/gcp-bootstrap.sh first."
  exit 1
fi

if ! gcloud compute networks vpc-access connectors describe "${VPC_CONNECTOR}" --region="${REGION}" >/dev/null 2>&1; then
  echo "Creating VPC connector ${VPC_CONNECTOR}."
  gcloud compute networks vpc-access connectors create "${VPC_CONNECTOR}" \
    --region="${REGION}" \
    --network=default \
    --range="${VPC_CONNECTOR_RANGE}"
else
  echo "  - ${VPC_CONNECTOR}: exists"
fi

if ! gcloud redis instances describe "${REDIS_INSTANCE}" --region="${REGION}" >/dev/null 2>&1; then
  echo "Creating Redis instance ${REDIS_INSTANCE}."
  gcloud redis instances create "${REDIS_INSTANCE}" \
    --region="${REGION}" \
    --tier=basic \
    --size=1 \
    --redis-version=redis_7_0
else
  echo "  - ${REDIS_INSTANCE}: exists"
fi

REDIS_HOST="$(gcloud redis instances describe "${REDIS_INSTANCE}" --region="${REGION}" --format="value(host)")"
put_secret "${SERVICE_PREFIX}-redis-url" "redis://${REDIS_HOST}:6379/0"
put_secret "${SERVICE_PREFIX}-celery-broker-url" "redis://${REDIS_HOST}:6379/1"
echo "  - Redis secrets updated"

if [ "${RUN_DEPLOY}" = "1" ]; then
  echo "Redeploying Cloud Run services to refresh connector/secrets."
  ./scripts/gcp-deploy-cloud-run.sh
else
  echo "Skipping Cloud Run redeploy. Set RUN_DEPLOY=1 to redeploy automatically."
fi

echo "Resume complete."
