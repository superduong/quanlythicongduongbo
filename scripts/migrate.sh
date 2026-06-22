#!/bin/bash
set -e
docker compose exec -T postgres psql -U rcpm -d road_construction_pm -f /docker-entrypoint-initdb.d/01-schema.sql
echo "Migration complete."
