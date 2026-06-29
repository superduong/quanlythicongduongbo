# Trien Khai GCP

Tai lieu nay mo ta luong deploy khuyen nghi cho source hien tai: Next.js frontend, FastAPI microservices, PostgreSQL, Redis/Celery, Cloud Storage va Qdrant.

## Kien Truc

- Cloud Run: `frontend`, `api-gateway`, `auth-service`, `boq-service`, `worklog-service`, `inventory-service`, `ai-service`, `analytics-service`.
- Cloud SQL for PostgreSQL: thay PostgreSQL container.
- Memorystore for Redis: thay Redis container.
- Cloud Storage: thay MinIO cho file BOQ/worklog.
- Secret Manager: luu `DATABASE_URL`, `JWT_SECRET_KEY`, Redis URL, API keys.
- Artifact Registry: luu Docker images.
- Qdrant: dung Qdrant Cloud hoac chay rieng tren GKE Autopilot.

Backend services duoc deploy voi `ingress=internal`; chi `api-gateway` va `frontend` public. Frontend goi `/api/*` cung domain, Next.js server proxy sang `API_GATEWAY_URL`, nen khong can expose tung backend ra internet.

## Chuan Bi

Can co:

- GCP project da bat billing.
- `gcloud` da login: `gcloud auth login`.
- Docker dang chay local neu build bang script local.
- File `.env.gcp` tao tu `infrastructure/gcp/env.example`.

```bash
cp infrastructure/gcp/env.example .env.gcp
```

Toi thieu can sua:

```bash
PROJECT_ID=your-gcp-project-id
REGION=asia-southeast1
GCS_BUCKET_BOQ=your-gcp-project-id-rcpm-boq-files
GCS_BUCKET_WORKLOG=your-gcp-project-id-rcpm-worklog-images
QDRANT_URL=https://your-qdrant-endpoint
OPENAI_API_KEY=your-key
```

Khong commit `.env.gcp` neu co secrets.

## Thu Tu Deploy

1. Tao ha tang managed:

```bash
./scripts/gcp-bootstrap.sh
```

Script nay tao Artifact Registry, service account runtime, Cloud SQL, database/user, Redis, VPC connector, Cloud Storage buckets va Secret Manager secrets.

2. Build va push images:

```bash
./scripts/gcp-build-push.sh
```

Mac dinh tag image la short Git SHA. Co the override:

```bash
IMAGE_TAG=v1 ./scripts/gcp-build-push.sh
```

3. Import schema vao Cloud SQL:

```bash
./scripts/gcp-migrate-db.sh
```

Script upload `database/schema.sql` len bucket tam va goi Cloud SQL import.

4. Deploy Cloud Run:

```bash
./scripts/gcp-deploy-cloud-run.sh
```

Sau khi xong, script se in URL frontend va API gateway.

## Bien Moi Truong Production

Cloud Run services dung cac bien chinh:

- `APP_ENV=production`
- `DEBUG=false`
- `DATABASE_URL` tu Secret Manager, dang Cloud SQL Unix socket.
- `REDIS_URL` va `CELERY_BROKER_URL` tu Secret Manager.
- `STORAGE_BACKEND=gcs`
- `GCS_BUCKET_BOQ`
- `GCS_BUCKET_WORKLOG`
- `API_GATEWAY_URL` tren frontend.
- `AUTH_SERVICE_URL`, `BOQ_SERVICE_URL`, `WORKLOG_SERVICE_URL`, `INVENTORY_SERVICE_URL`, `AI_SERVICE_URL`, `ANALYTICS_SERVICE_URL` tren gateway.

## Diem Can Xu Ly Rieng

Celery worker cho BOQ import chua duoc deploy trong script Cloud Run. Day la process dai han, phu hop hon voi GKE Autopilot hoac Compute Engine managed instance. Neu muon serverless hoan toan, nen refactor luong BOQ import sang Cloud Tasks hoac Cloud Run Jobs theo tung job import.

Qdrant khong co managed service native tren GCP. De van hanh it nhat, dung Qdrant Cloud va set `QDRANT_URL`/`QDRANT_API_KEY`. Neu du lieu vector can nam trong VPC, dung GKE Autopilot voi persistent disk va snapshot policy.

Prometheus/Grafana chua duoc deploy o giai doan nay. Ban dau nen dung Cloud Logging/Monitoring; sau khi traffic on dinh co the bo sung managed Prometheus/Grafana.

## Kiem Tra Sau Deploy

Kiem tra health:

```bash
curl "$(gcloud run services describe api-gateway --region=${REGION:-asia-southeast1} --format='value(status.url)')/health"
```

Kiem tra logs:

```bash
gcloud run services logs read api-gateway --region=${REGION:-asia-southeast1}
gcloud run services logs read frontend --region=${REGION:-asia-southeast1}
```

Neu frontend login loi ket noi, kiem tra bien `API_GATEWAY_URL` cua service `frontend` va logs route `/api/*`.

