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
REPOSITORY="${REPOSITORY:-rcpm-containers}"
SERVICE_PREFIX="${SERVICE_PREFIX:-rcpm}"
RUNTIME_SERVICE_ACCOUNT="${RUNTIME_SERVICE_ACCOUNT:-rcpm-cloud-run}"
SQL_INSTANCE="${SQL_INSTANCE:-rcpm-postgres}"
SQL_DATABASE="${SQL_DATABASE:-road_construction_pm}"
SQL_USER="${SQL_USER:-rcpm}"
SQL_EDITION="${SQL_EDITION:-ENTERPRISE}"
SQL_TIER="${SQL_TIER:-db-custom-1-3840}"
SQL_AVAILABILITY_TYPE="${SQL_AVAILABILITY_TYPE:-ZONAL}"
REDIS_INSTANCE="${REDIS_INSTANCE:-rcpm-redis}"
VPC_CONNECTOR="${VPC_CONNECTOR:-rcpm-serverless}"
VPC_CONNECTOR_RANGE="${VPC_CONNECTOR_RANGE:-10.8.0.0/28}"
GCS_BUCKET_BOQ="${GCS_BUCKET_BOQ:-${PROJECT_ID}-${SERVICE_PREFIX}-boq-files}"
GCS_BUCKET_WORKLOG="${GCS_BUCKET_WORKLOG:-${PROJECT_ID}-${SERVICE_PREFIX}-worklog-images}"

gcloud config set project "${PROJECT_ID}" >/dev/null

gcloud services enable \
  artifactregistry.googleapis.com \
  cloudbuild.googleapis.com \
  compute.googleapis.com \
  run.googleapis.com \
  secretmanager.googleapis.com \
  sqladmin.googleapis.com \
  redis.googleapis.com \
  storage.googleapis.com \
  vpcaccess.googleapis.com

if ! gcloud artifacts repositories describe "${REPOSITORY}" --location="${REGION}" >/dev/null 2>&1; then
  gcloud artifacts repositories create "${REPOSITORY}" \
    --repository-format=docker \
    --location="${REGION}" \
    --description="RCPM application images"
fi

SERVICE_ACCOUNT_EMAIL="${RUNTIME_SERVICE_ACCOUNT}@${PROJECT_ID}.iam.gserviceaccount.com"
if ! gcloud iam service-accounts describe "${SERVICE_ACCOUNT_EMAIL}" >/dev/null 2>&1; then
  gcloud iam service-accounts create "${RUNTIME_SERVICE_ACCOUNT}" \
    --display-name="RCPM Cloud Run runtime"
fi

for _ in $(seq 1 12); do
  if gcloud iam service-accounts describe "${SERVICE_ACCOUNT_EMAIL}" >/dev/null 2>&1; then
    break
  fi
  sleep 5
done

for role in \
  roles/cloudsql.client \
  roles/secretmanager.secretAccessor \
  roles/storage.objectAdmin
do
  gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
    --member="serviceAccount:${SERVICE_ACCOUNT_EMAIL}" \
    --role="${role}" \
    --quiet >/dev/null
done

if ! gcloud sql instances describe "${SQL_INSTANCE}" >/dev/null 2>&1; then
  gcloud sql instances create "${SQL_INSTANCE}" \
    --database-version=POSTGRES_16 \
    --edition="${SQL_EDITION}" \
    --region="${REGION}" \
    --tier="${SQL_TIER}" \
    --storage-type=SSD \
    --storage-size=20GB \
    --availability-type="${SQL_AVAILABILITY_TYPE}" \
    --backup-start-time=17:00
fi

if ! gcloud sql databases describe "${SQL_DATABASE}" --instance="${SQL_INSTANCE}" >/dev/null 2>&1; then
  gcloud sql databases create "${SQL_DATABASE}" --instance="${SQL_INSTANCE}"
fi

secret_exists() {
  gcloud secrets describe "$1" >/dev/null 2>&1
}

put_secret() {
  local name="$1"
  local value="$2"
  if secret_exists "${name}"; then
    printf "%s" "${value}" | gcloud secrets versions add "${name}" --data-file=- >/dev/null
  else
    printf "%s" "${value}" | gcloud secrets create "${name}" \
      --replication-policy=automatic \
      --data-file=- >/dev/null
  fi
}

DB_PASSWORD="${DB_PASSWORD:-}"
if [ -z "${DB_PASSWORD}" ] && secret_exists "${SERVICE_PREFIX}-db-password"; then
  DB_PASSWORD="$(gcloud secrets versions access latest --secret="${SERVICE_PREFIX}-db-password")"
fi
if [ -z "${DB_PASSWORD}" ]; then
  DB_PASSWORD="$(openssl rand -hex 24)"
fi

gcloud sql users create "${SQL_USER}" \
  --instance="${SQL_INSTANCE}" \
  --password="${DB_PASSWORD}" >/dev/null 2>&1 || \
gcloud sql users set-password "${SQL_USER}" \
  --instance="${SQL_INSTANCE}" \
  --password="${DB_PASSWORD}" >/dev/null

INSTANCE_CONNECTION_NAME="${PROJECT_ID}:${REGION}:${SQL_INSTANCE}"
DATABASE_URL="postgresql+asyncpg://${SQL_USER}:${DB_PASSWORD}@/${SQL_DATABASE}?host=/cloudsql/${INSTANCE_CONNECTION_NAME}"

put_secret "${SERVICE_PREFIX}-db-password" "${DB_PASSWORD}"
put_secret "${SERVICE_PREFIX}-database-url" "${DATABASE_URL}"
put_secret "${SERVICE_PREFIX}-jwt-secret" "${JWT_SECRET_KEY:-$(openssl rand -hex 32)}"

if [ -n "${OPENAI_API_KEY:-}" ]; then
  put_secret "${SERVICE_PREFIX}-openai-api-key" "${OPENAI_API_KEY}"
fi
if [ -n "${QDRANT_API_KEY:-}" ]; then
  put_secret "${SERVICE_PREFIX}-qdrant-api-key" "${QDRANT_API_KEY}"
fi

if ! gcloud compute networks vpc-access connectors describe "${VPC_CONNECTOR}" --region="${REGION}" >/dev/null 2>&1; then
  gcloud compute networks vpc-access connectors create "${VPC_CONNECTOR}" \
    --region="${REGION}" \
    --network=default \
    --range="${VPC_CONNECTOR_RANGE}"
fi

if ! gcloud redis instances describe "${REDIS_INSTANCE}" --region="${REGION}" >/dev/null 2>&1; then
  gcloud redis instances create "${REDIS_INSTANCE}" \
    --region="${REGION}" \
    --tier=basic \
    --size=1 \
    --redis-version=redis_7_0
fi

REDIS_HOST="$(gcloud redis instances describe "${REDIS_INSTANCE}" --region="${REGION}" --format="value(host)")"
put_secret "${SERVICE_PREFIX}-redis-url" "redis://${REDIS_HOST}:6379/0"
put_secret "${SERVICE_PREFIX}-celery-broker-url" "redis://${REDIS_HOST}:6379/1"

for bucket in "${GCS_BUCKET_BOQ}" "${GCS_BUCKET_WORKLOG}"; do
  if ! gcloud storage buckets describe "gs://${bucket}" >/dev/null 2>&1; then
    gcloud storage buckets create "gs://${bucket}" \
      --location="${REGION}" \
      --uniform-bucket-level-access
  fi
done

echo "Bootstrap complete."
echo "Runtime service account: ${SERVICE_ACCOUNT_EMAIL}"
echo "Cloud SQL instance connection: ${INSTANCE_CONNECTION_NAME}"
echo "BOQ bucket: gs://${GCS_BUCKET_BOQ}"
echo "Worklog bucket: gs://${GCS_BUCKET_WORKLOG}"
