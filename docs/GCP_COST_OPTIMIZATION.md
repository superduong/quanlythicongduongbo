# GCP Cost Optimization For Demo

This project is deployed for demo purposes. The main monthly cost drivers are:

- Cloud SQL PostgreSQL
- Memorystore Redis
- Serverless VPC Access connector
- Optional Qdrant Cloud

Cloud Run is already configured with `min-instances=0`, so it is cheap when idle.

## Recommended Demo Mode

Use this mode after a demo or interview when the app does not need to stay online:

```bash
./scripts/gcp-pause-demo.sh
```

This script:

- Sets Cloud Run services to `min=0`, `max=1`.
- Stops Cloud SQL with `activation-policy=NEVER`.
- Keeps Redis and VPC connector by default.

The app will still show a frontend cold start if accessed, but database-backed features like login will not work while Cloud SQL is stopped.

Resume before a demo:

```bash
./scripts/gcp-resume-demo.sh
```

This script:

- Starts Cloud SQL with `activation-policy=ALWAYS`.
- Recreates Redis/VPC connector if they were deleted.
- Updates Redis secrets.
- Redeploys Cloud Run services to refresh runtime configuration.

## Deeper Savings

Redis and VPC connector still cost money while kept. For deeper savings:

```bash
DELETE_REDIS=1 DELETE_VPC_CONNECTOR=1 ./scripts/gcp-pause-demo.sh
```

Use this only when you are comfortable waiting for Redis/VPC connector recreation on resume.

Resume:

```bash
./scripts/gcp-resume-demo.sh
```

## Qdrant Cloud

Pause or delete the Qdrant cluster from the Qdrant Cloud UI when not demoing. This is outside GCP billing.

After rotating or changing Qdrant credentials, update Secret Manager and Cloud Run:

```bash
printf "%s" "NEW_QDRANT_API_KEY" | \
  gcloud secrets versions add rcpm-qdrant-api-key --data-file=-

gcloud run services update ai-service \
  --region=asia-southeast1 \
  --update-env-vars="QDRANT_URL=https://your-qdrant-url:6333" \
  --update-secrets="QDRANT_API_KEY=rcpm-qdrant-api-key:latest"
```

## Check Current Cost Drivers

Cloud SQL:

```bash
gcloud sql instances describe rcpm-postgres \
  --format="value(settings.tier,settings.dataDiskSizeGb,settings.activationPolicy,state)"
```

Redis:

```bash
gcloud redis instances describe rcpm-redis \
  --region=asia-southeast1 \
  --format="value(tier,memorySizeGb,state,host)"
```

VPC connector:

```bash
gcloud compute networks vpc-access connectors describe rcpm-serverless \
  --region=asia-southeast1 \
  --format="value(machineType,minInstances,maxInstances,state)"
```

Cloud Run:

```bash
gcloud run services list --region=asia-southeast1
```

