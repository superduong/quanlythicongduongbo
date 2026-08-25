#!/usr/bin/env bash
set -euo pipefail

LOCATION="${LOCATION:-southeastasia}"
ENVIRONMENT_NAME="${ENVIRONMENT_NAME:-prod}"
RESOURCE_GROUP="${RESOURCE_GROUP:-rg-tpt-${ENVIRONMENT_NAME}}"
NAME_SUFFIX="${NAME_SUFFIX:-$(openssl rand -hex 3)}"
POSTGRES_ADMIN_LOGIN="${POSTGRES_ADMIN_LOGIN:-rcpmadmin}"
POSTGRES_DATABASE_NAME="${POSTGRES_DATABASE_NAME:-road_construction_pm}"

if [[ -z "${POSTGRES_ADMIN_PASSWORD:-}" ]]; then
  echo "Missing POSTGRES_ADMIN_PASSWORD. Example:"
  echo "POSTGRES_ADMIN_PASSWORD='Use-A-Strong-Password-Here' ./scripts/azure-provision.sh"
  exit 1
fi

echo "Creating resource group: ${RESOURCE_GROUP} (${LOCATION})"
az group create \
  --name "$RESOURCE_GROUP" \
  --location "$LOCATION" \
  --output table

echo "Deploying Azure infrastructure with suffix: ${NAME_SUFFIX}"
az deployment group create \
  --resource-group "$RESOURCE_GROUP" \
  --template-file infrastructure/azure/main.bicep \
  --parameters \
    location="$LOCATION" \
    environmentName="$ENVIRONMENT_NAME" \
    nameSuffix="$NAME_SUFFIX" \
    postgresAdminLogin="$POSTGRES_ADMIN_LOGIN" \
    postgresAdminPassword="$POSTGRES_ADMIN_PASSWORD" \
    postgresDatabaseName="$POSTGRES_DATABASE_NAME" \
  --query properties.outputs \
  --output json

echo
echo "Provisioning complete."
echo "Save the JSON outputs above. You will use them as GitHub Actions variables."
