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
REGISTRY="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}"

gcloud config set project "${PROJECT_ID}" >/dev/null
gcloud auth configure-docker "${REGION}-docker.pkg.dev" --quiet

build_and_push() {
  local name="$1"
  local dockerfile="$2"
  local context="$3"
  local image="${REGISTRY}/${name}:${IMAGE_TAG}"

  docker build -t "${image}" -f "${dockerfile}" "${context}"
  docker push "${image}"
  echo "Pushed ${image}"
}

build_and_push "api-gateway" "services/api-gateway/Dockerfile" "."
build_and_push "auth-service" "services/auth-service/Dockerfile" "."
build_and_push "boq-service" "services/boq-service/Dockerfile" "."
build_and_push "worklog-service" "services/worklog-service/Dockerfile" "."
build_and_push "inventory-service" "services/inventory-service/Dockerfile" "."
build_and_push "ai-service" "services/ai-service/Dockerfile" "."
build_and_push "analytics-service" "services/analytics-service/Dockerfile" "."
build_and_push "frontend" "frontend/Dockerfile" "frontend"

echo "All images pushed with tag ${IMAGE_TAG}."
