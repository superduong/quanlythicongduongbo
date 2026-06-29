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

gcloud builds submit . \
  --config="infrastructure/gcp/cloudbuild.yaml" \
  --region="${REGION}" \
  --substitutions="_REGISTRY=${REGISTRY},_TAG=${IMAGE_TAG}"

echo "All images pushed with tag ${IMAGE_TAG} by Cloud Build."
