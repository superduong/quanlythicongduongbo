#!/usr/bin/env bash
set -euo pipefail

if [[ -z "${POSTGRES_HOST:-}" || -z "${POSTGRES_USERNAME:-}" || -z "${POSTGRES_DATABASE:-}" || -z "${PGPASSWORD:-}" ]]; then
  echo "Missing database environment variables."
  echo "Required:"
  echo "  POSTGRES_HOST=<server>.postgres.database.azure.com"
  echo "  POSTGRES_USERNAME=<admin-user>"
  echo "  POSTGRES_DATABASE=road_construction_pm"
  echo "  PGPASSWORD=<password>"
  exit 1
fi

PSQL_ARGS=(
  "host=${POSTGRES_HOST}"
  "port=5432"
  "dbname=${POSTGRES_DATABASE}"
  "user=${POSTGRES_USERNAME}"
  "sslmode=require"
)

echo "Applying base schema..."
psql "${PSQL_ARGS[@]}" -v ON_ERROR_STOP=1 -f database/schema.sql

if [[ -f database/analytics_views.sql ]]; then
  echo "Applying analytics views..."
  psql "${PSQL_ARGS[@]}" -v ON_ERROR_STOP=1 -f database/analytics_views.sql
fi

echo "Database import complete."
