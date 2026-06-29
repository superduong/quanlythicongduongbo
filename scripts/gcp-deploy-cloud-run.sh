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
IMAGE_TAG="${IMAGE_TAG:-$(git rev-parse --short HEAD 2>/dev/null || printf latest)}"
SERVICE_PREFIX="${SERVICE_PREFIX:-rcpm}"
RUNTIME_SERVICE_ACCOUNT="${RUNTIME_SERVICE_ACCOUNT:-rcpm-cloud-run}"
SQL_INSTANCE="${SQL_INSTANCE:-rcpm-postgres}"
VPC_CONNECTOR="${VPC_CONNECTOR:-rcpm-serverless}"
GCS_BUCKET_BOQ="${GCS_BUCKET_BOQ:-${PROJECT_ID}-${SERVICE_PREFIX}-boq-files}"
GCS_BUCKET_WORKLOG="${GCS_BUCKET_WORKLOG:-${PROJECT_ID}-${SERVICE_PREFIX}-worklog-images}"
LLM_PROVIDER="${LLM_PROVIDER:-openai}"
LLM_MODEL="${LLM_MODEL:-gpt-4o-mini}"
MIN_INSTANCES="${MIN_INSTANCES:-0}"
MAX_INSTANCES="${MAX_INSTANCES:-10}"
REGISTRY="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}"
SERVICE_ACCOUNT_EMAIL="${RUNTIME_SERVICE_ACCOUNT}@${PROJECT_ID}.iam.gserviceaccount.com"
INSTANCE_CONNECTION_NAME="${PROJECT_ID}:${REGION}:${SQL_INSTANCE}"

gcloud config set project "${PROJECT_ID}" >/dev/null

secret_exists() {
  gcloud secrets describe "$1" >/dev/null 2>&1
}

image() {
  printf "%s/%s:%s" "${REGISTRY}" "$1" "${IMAGE_TAG}"
}

service_url() {
  gcloud run services describe "$1" \
    --region="${REGION}" \
    --format="value(status.url)"
}

deploy_run_service() {
  local name="$1"
  local port="$2"
  local ingress="$3"
  local cpu="$4"
  local memory="$5"
  local env_vars="$6"
  local secrets="$7"
  shift 7

  gcloud run deploy "${name}" \
    --image="$(image "${name}")" \
    --platform=managed \
    --region="${REGION}" \
    --service-account="${SERVICE_ACCOUNT_EMAIL}" \
    --port="${port}" \
    --ingress="${ingress}" \
    --allow-unauthenticated \
    --cpu="${cpu}" \
    --memory="${memory}" \
    --min-instances="${MIN_INSTANCES}" \
    --max-instances="${MAX_INSTANCES}" \
    --set-env-vars="${env_vars}" \
    --set-secrets="${secrets}" \
    "$@"
}

DB_SECRETS="DATABASE_URL=${SERVICE_PREFIX}-database-url:latest,JWT_SECRET_KEY=${SERVICE_PREFIX}-jwt-secret:latest"
REDIS_SECRETS="REDIS_URL=${SERVICE_PREFIX}-redis-url:latest,CELERY_BROKER_URL=${SERVICE_PREFIX}-celery-broker-url:latest"
BASE_BACKEND_ENV="APP_ENV=production,DEBUG=false,STORAGE_BACKEND=gcs,GCS_BUCKET_BOQ=${GCS_BUCKET_BOQ},GCS_BUCKET_WORKLOG=${GCS_BUCKET_WORKLOG}"
DB_FLAGS=(--add-cloudsql-instances="${INSTANCE_CONNECTION_NAME}")
REDIS_FLAGS=(--vpc-connector="${VPC_CONNECTOR}" --vpc-egress=private-ranges-only)

deploy_run_service "auth-service" "8001" "internal" "1" "512Mi" \
  "${BASE_BACKEND_ENV}" \
  "${DB_SECRETS},${REDIS_SECRETS}" \
  "${DB_FLAGS[@]}" "${REDIS_FLAGS[@]}"

deploy_run_service "boq-service" "8002" "internal" "1" "1Gi" \
  "${BASE_BACKEND_ENV}" \
  "${DB_SECRETS},${REDIS_SECRETS}" \
  "${DB_FLAGS[@]}" "${REDIS_FLAGS[@]}"

deploy_run_service "worklog-service" "8003" "internal" "1" "1Gi" \
  "${BASE_BACKEND_ENV}" \
  "${DB_SECRETS},${REDIS_SECRETS}" \
  "${DB_FLAGS[@]}" "${REDIS_FLAGS[@]}"

deploy_run_service "inventory-service" "8004" "internal" "1" "512Mi" \
  "${BASE_BACKEND_ENV}" \
  "${DB_SECRETS},${REDIS_SECRETS}" \
  "${DB_FLAGS[@]}" "${REDIS_FLAGS[@]}"

AI_SECRETS="${DB_SECRETS},${REDIS_SECRETS}"
if secret_exists "${SERVICE_PREFIX}-openai-api-key"; then
  AI_SECRETS="${AI_SECRETS},OPENAI_API_KEY=${SERVICE_PREFIX}-openai-api-key:latest"
fi
if secret_exists "${SERVICE_PREFIX}-qdrant-api-key"; then
  AI_SECRETS="${AI_SECRETS},QDRANT_API_KEY=${SERVICE_PREFIX}-qdrant-api-key:latest"
fi

deploy_run_service "ai-service" "8005" "internal" "2" "2Gi" \
  "${BASE_BACKEND_ENV},QDRANT_URL=${QDRANT_URL:-},LLM_PROVIDER=${LLM_PROVIDER},LLM_MODEL=${LLM_MODEL}" \
  "${AI_SECRETS}" \
  "${DB_FLAGS[@]}" "${REDIS_FLAGS[@]}"

deploy_run_service "analytics-service" "8006" "internal" "1" "1Gi" \
  "${BASE_BACKEND_ENV}" \
  "${DB_SECRETS},${REDIS_SECRETS}" \
  "${DB_FLAGS[@]}" "${REDIS_FLAGS[@]}"

AUTH_SERVICE_URL="$(service_url auth-service)"
BOQ_SERVICE_URL="$(service_url boq-service)"
WORKLOG_SERVICE_URL="$(service_url worklog-service)"
INVENTORY_SERVICE_URL="$(service_url inventory-service)"
AI_SERVICE_URL="$(service_url ai-service)"
ANALYTICS_SERVICE_URL="$(service_url analytics-service)"

GATEWAY_ENV="APP_ENV=production,DEBUG=false,CORS_ORIGINS=${FRONTEND_URL:-http://localhost:3000},AUTH_SERVICE_URL=${AUTH_SERVICE_URL},BOQ_SERVICE_URL=${BOQ_SERVICE_URL},WORKLOG_SERVICE_URL=${WORKLOG_SERVICE_URL},INVENTORY_SERVICE_URL=${INVENTORY_SERVICE_URL},AI_SERVICE_URL=${AI_SERVICE_URL},ANALYTICS_SERVICE_URL=${ANALYTICS_SERVICE_URL}"
deploy_run_service "api-gateway" "8000" "all" "1" "512Mi" \
  "${GATEWAY_ENV}" \
  "JWT_SECRET_KEY=${SERVICE_PREFIX}-jwt-secret:latest,REDIS_URL=${SERVICE_PREFIX}-redis-url:latest" \
  "${REDIS_FLAGS[@]}"

API_GATEWAY_URL="$(service_url api-gateway)"

gcloud run deploy "frontend" \
  --image="$(image frontend)" \
  --platform=managed \
  --region="${REGION}" \
  --service-account="${SERVICE_ACCOUNT_EMAIL}" \
  --port=3000 \
  --ingress=all \
  --allow-unauthenticated \
  --cpu=1 \
  --memory=512Mi \
  --min-instances="${MIN_INSTANCES}" \
  --max-instances="${MAX_INSTANCES}" \
  --set-env-vars="APP_ENV=production,API_GATEWAY_URL=${API_GATEWAY_URL},API_BACKEND_URL=${API_GATEWAY_URL}"

FRONTEND_URL="$(service_url frontend)"

echo "Deployment complete."
echo "Frontend: ${FRONTEND_URL}"
echo "API Gateway: ${API_GATEWAY_URL}"
echo "Backend services are deployed with internal ingress."
echo "Note: Celery workers are not deployed by this script. Deploy BOQ workers on GKE/Compute Engine or refactor to Cloud Tasks before enabling large BOQ imports."
echo "Run database migration separately before first login:"
echo "  ./scripts/gcp-migrate-db.sh"
