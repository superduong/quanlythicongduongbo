# Azure Deployment Guide

Tài liệu này triển khai source hiện tại lên Azure theo hướng thực tế nhất: Docker images từ GitHub Actions, chạy trên Azure Container Apps, dùng PostgreSQL/Redis managed.

## 1. Kiến trúc

Production target:

```text
GitHub Actions
  -> Azure Container Registry
  -> Azure Container Apps
       - frontend, api-gateway: external ingress
       - auth/boq/worklog/inventory/ai/analytics: internal ingress
       - boq-worker: no ingress
  -> Azure Database for PostgreSQL Flexible Server
  -> Azure Cache for Redis
  -> Azure Storage Account
```

Source hiện tại vẫn dùng MinIO SDK và Qdrant URL. Workflow deploy thêm `minio` và `qdrant` Container Apps ở chế độ compatibility để chạy được nhanh. Với production thật, nên refactor MinIO sang Azure Blob Storage và cân nhắc Qdrant Cloud hoặc Azure AI Search vector search.

## 2. Chuẩn bị local

Cài Azure CLI và đăng nhập:

```bash
az login
az account set --subscription "<subscription-id>"
```

Kiểm tra repo không push secret:

```bash
git status --short
git ls-files .env
```

Nếu `.env` đã từng bị push lên GitHub, phải xóa khỏi git history hoặc ít nhất rotate toàn bộ secret/password/API key trước khi deploy.

## 3. Tạo hạ tầng Azure

Chạy script provision:

```bash
chmod +x scripts/azure-provision.sh

POSTGRES_ADMIN_PASSWORD="Change-This-To-A-Strong-Password-123!" \
ENVIRONMENT_NAME=prod \
LOCATION=southeastasia \
NAME_SUFFIX=tpt001 \
./scripts/azure-provision.sh
```

Script này gọi `infrastructure/azure/main.bicep` để tạo:

- Resource Group nếu chưa có.
- Azure Container Registry.
- Azure Container Apps Environment.
- Log Analytics Workspace.
- PostgreSQL Flexible Server.
- Azure Cache for Redis.
- Storage Account, Blob containers và file shares.
- Key Vault.
- User-assigned identity có quyền `AcrPull`.

Sau khi chạy xong, lưu phần output JSON. Các giá trị quan trọng:

- `acrName`
- `acrLoginServer`
- `acrPullIdentityResourceId`
- `containerAppsEnvironmentName`
- `postgresFullyQualifiedDomainName`
- `postgresDatabaseName`
- `redisName`
- `storageAccountName`
- `keyVaultName`

## 4. Import database

Máy local cần có `psql`. Sau đó chạy:

```bash
chmod +x scripts/azure-import-db.sh

POSTGRES_HOST="<postgresFullyQualifiedDomainName>" \
POSTGRES_USERNAME="rcpmadmin" \
POSTGRES_DATABASE="road_construction_pm" \
PGPASSWORD="Change-This-To-A-Strong-Password-123!" \
./scripts/azure-import-db.sh
```

Script sẽ apply:

- `database/schema.sql`
- `database/analytics_views.sql` nếu tồn tại

Nếu Azure PostgreSQL chặn IP máy bạn, vào PostgreSQL Flexible Server -> Networking -> thêm firewall rule cho public IP hiện tại.

## 5. Tạo GitHub OIDC cho Azure

Workflow dùng `azure/login@v2` với OIDC, không dùng publish profile.

Tạo Azure AD app:

```bash
APP_NAME="github-tpt-prod"
SUBSCRIPTION_ID="$(az account show --query id -o tsv)"
RESOURCE_GROUP="rg-tpt-prod"

APP_ID=$(az ad app create --display-name "$APP_NAME" --query appId -o tsv)
az ad sp create --id "$APP_ID"

az role assignment create \
  --assignee "$APP_ID" \
  --role Contributor \
  --scope "/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP"
```

Tạo federated credential, thay `OWNER/REPO` bằng GitHub repo của bạn:

```bash
az ad app federated-credential create \
  --id "$APP_ID" \
  --parameters '{
    "name": "github-main",
    "issuer": "https://token.actions.githubusercontent.com",
    "subject": "repo:OWNER/REPO:ref:refs/heads/main",
    "description": "GitHub Actions main branch",
    "audiences": ["api://AzureADTokenExchange"]
  }'
```

Lấy tenant:

```bash
az account show --query tenantId -o tsv
```

## 6. Cấu hình GitHub Secrets

Vào GitHub repo -> Settings -> Secrets and variables -> Actions.

Tạo Secrets:

```text
AZURE_CLIENT_ID=<APP_ID ở bước 5>
AZURE_TENANT_ID=<tenant-id>
AZURE_SUBSCRIPTION_ID=<subscription-id>

POSTGRES_USERNAME=rcpmadmin
POSTGRES_PASSWORD=<postgres-password>

JWT_SECRET_KEY=<random-string-64-chars>
OPENAI_API_KEY=<openai-or-azure-openai-key>

MINIO_ROOT_USER=<random-minio-user>
MINIO_ROOT_PASSWORD=<random-minio-password>
```

Tạo Variables:

```text
AZURE_RESOURCE_GROUP=rg-tpt-prod
AZURE_LOCATION=southeastasia
AZURE_ACR_NAME=<acrName>
AZURE_CONTAINERAPPS_ENVIRONMENT=<containerAppsEnvironmentName>
AZURE_ACR_PULL_IDENTITY_ID=<acrPullIdentityResourceId>
AZURE_REDIS_NAME=<redisName>

POSTGRES_HOST=<postgresFullyQualifiedDomainName>
POSTGRES_DATABASE=road_construction_pm

CORS_ORIGINS=https://<frontend-domain-sau-khi-deploy>
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
```

Lần đầu chưa có frontend domain, có thể tạm set:

```text
CORS_ORIGINS=*
```

Sau khi deploy xong, đổi lại thành domain thật để khóa CORS.

## 7. Chạy deploy

Có 2 cách:

1. Push vào `main`.
2. Vào GitHub Actions -> `Deploy to Azure Container Apps` -> Run workflow.

Workflow sẽ:

1. Login Azure bằng OIDC.
2. Build 8 images:
   - `frontend`
   - `api-gateway`
   - `auth-service`
   - `boq-service`
   - `worklog-service`
   - `inventory-service`
   - `ai-service`
   - `analytics-service`
3. Push images lên ACR.
4. Deploy `minio` và `qdrant` compatibility apps.
5. Deploy internal API services.
6. Deploy `boq-worker`.
7. Deploy `api-gateway` external.
8. Deploy `frontend` external.
9. Smoke test `https://<api-gateway>/health`.

## 8. Kiểm tra sau deploy

Lấy URL:

```bash
az containerapp show -g rg-tpt-prod -n frontend --query properties.configuration.ingress.fqdn -o tsv
az containerapp show -g rg-tpt-prod -n api-gateway --query properties.configuration.ingress.fqdn -o tsv
```

Test gateway:

```bash
curl https://<api-gateway-fqdn>/health
```

Xem logs:

```bash
az containerapp logs show -g rg-tpt-prod -n api-gateway --follow
az containerapp logs show -g rg-tpt-prod -n auth-service --follow
az containerapp logs show -g rg-tpt-prod -n boq-worker --follow
```

## 9. Những điểm cần nâng cấp trước production thật

Các file deploy hiện tại ưu tiên chạy được nhanh từ source hiện có. Trước khi mở cho người dùng thật, nên làm tiếp:

- Refactor `services/boq-service/app/services/minio_client.py` sang Azure Blob Storage adapter.
- Lưu app secret bằng Container Apps secret hoặc Key Vault reference thay vì env var trực tiếp từ GitHub Actions.
- Gắn custom domain qua Azure Front Door + WAF.
- Khóa `CORS_ORIGINS` về đúng frontend domain.
- Bật private networking cho PostgreSQL/Redis nếu ngân sách và network setup cho phép.
- Thêm autoscale rule cho `boq-worker` theo Redis queue length.
- Thêm backup/snapshot cho Qdrant nếu tiếp tục self-host.
- Thêm health probe/liveness readiness rõ ràng cho từng service.

## 10. Troubleshooting nhanh

Nếu container pull image lỗi:

```bash
az role assignment list \
  --assignee "<acrPullIdentityPrincipalId>" \
  --scope "<acrResourceId>" \
  --output table
```

Nếu database connect lỗi:

- Kiểm tra `DATABASE_URL` có `?ssl=require`.
- Kiểm tra firewall PostgreSQL.
- Kiểm tra username/password trong GitHub Secrets.

Nếu frontend gọi API lỗi CORS:

- Kiểm tra `CORS_ORIGINS`.
- Deploy lại `api-gateway`.
- Không để production dùng `*` lâu dài.

Nếu MinIO mất file sau restart:

- Đây là giới hạn của compatibility deployment.
- Cách đúng là chuyển file storage sang Azure Blob Storage.
