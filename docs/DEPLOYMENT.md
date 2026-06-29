# Deployment Strategy

## Environments

| Env | Purpose | Infra |
|-----|---------|-------|
| `dev` | Local Docker Compose | Single node |
| `staging` | Integration testing | K8s / Docker Swarm |
| `prod` | Production | K8s + managed PostgreSQL |

For the Google Cloud path, see [GCP Deployment](./GCP_DEPLOYMENT.md).

## Local Development

```bash
cp .env.example .env
docker compose up -d postgres redis minio qdrant
# Run migrations
./scripts/migrate.sh
# Start services
docker compose up --build
```

Frontend: `cd frontend && npm run dev` → http://localhost:3000

## Production Best Practices

### 1. Database
- Managed PostgreSQL (RDS/Cloud SQL) with automated backups
- Connection pooling via PgBouncer
- Monthly partitions for `work_logs`, `audit_logs`

### 2. Secrets
- Vault / AWS Secrets Manager for JWT secret, LLM API keys
- Never commit `.env` files

### 3. Scaling
- HPA on CPU/memory for API services
- Separate Celery worker pools: `boq`, `ai`, `default`
- Redis Cluster for HA

### 4. CI/CD Pipeline (GitHub Actions)

```yaml
# .github/workflows/ci.yml
- lint (ruff, mypy)
- test (pytest per service)
- build Docker images
- push to registry
- deploy staging → smoke test → deploy prod
```

### 5. Observability
- Structured JSON logging (correlation_id per request)
- Prometheus + Grafana alerts: p99 latency > 2s, queue depth > 1000
- LangFuse dashboard for AI cost monitoring

### 6. Disaster Recovery
- PostgreSQL PITR backup daily
- MinIO versioning enabled
- Qdrant snapshot weekly

### 7. Zero-Downtime Deploy
- Blue/green or rolling updates
- Run migrations before app deploy (backward compatible)
- Health checks: `/health`, `/ready`

## Resource Sizing (Initial)

| Component | CPU | RAM |
|-----------|-----|-----|
| API Gateway | 0.5 | 512MB |
| Each Service | 1 | 1GB |
| Celery Worker (AI) | 2 | 4GB |
| PostgreSQL | 4 | 16GB |
| Redis | 1 | 2GB |
