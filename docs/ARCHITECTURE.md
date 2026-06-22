# AI-Powered Road Construction Project Management Platform

## 1. System Overview

Nền tảng quản lý thi công đường bộ tích hợp AI, kiến trúc **microservices event-driven** với FastAPI backend và Next.js frontend.

```mermaid
flowchart TB
    subgraph Client
        WEB[Next.js Web App]
        MOB[Mobile PWA - future]
    end

    subgraph Edge
        NGINX[Nginx Reverse Proxy]
        GW[API Gateway :8000]
    end

    subgraph Services
        AUTH[Auth Service :8001]
        BOQ[BOQ Service :8002]
        WL[Worklog Service :8003]
        INV[Inventory Service :8004]
        AI[AI Service :8005]
        AN[Analytics Service :8006]
    end

    subgraph Data
        PG[(PostgreSQL)]
        REDIS[(Redis Cache/Queue)]
        MINIO[(MinIO Object Storage)]
        QDRANT[(Qdrant Vector DB)]
    end

    subgraph Async
        CELERY[Celery Workers]
        WS[WebSocket Hub]
    end

    subgraph Observability
        PROM[Prometheus]
        GRAF[Grafana]
        LF[LangFuse]
    end

    WEB --> NGINX --> GW
    GW --> AUTH & BOQ & WL & INV & AI & AN
    AUTH & BOQ & WL & INV & AN --> PG
    GW --> REDIS
    BOQ & WL & INV --> MINIO
    AI --> QDRANT & LF
    BOQ & WL & INV & AI --> CELERY
    WL --> WS
    CELERY --> REDIS
    Services --> PROM
```

## 2. Microservices Boundaries

| Service | Responsibility | Port |
|---------|----------------|------|
| **api-gateway** | Routing, rate limit, JWT validation, WebSocket proxy | 8000 |
| **auth-service** | Users, RBAC, JWT issue/refresh | 8001 |
| **boq-service** | Excel BOQ import, tree hierarchy, progress mapping | 8002 |
| **worklog-service** | Daily logs, images, GPS, weather, WebSocket events | 8003 |
| **inventory-service** | Warehouses, FIFO/LIFO, materials, equipment | 8004 |
| **ai-service** | RAG, agents, OCR, reports, LangFuse tracing | 8005 |
| **analytics-service** | Semantic layer, metric registry, BI chart specs (ECharts) | 8006 |

## 3. Event-Driven Architecture

### Domain Events (Redis Streams / Celery)

```
boq.imported          → ai-service (structure detection)
boq.item.updated      → worklog-service (progress sync)
worklog.created       → ai-service (journal generation)
worklog.progress      → ai-service (delay detection)
inventory.transaction → ai-service (anomaly detection)
inventory.low_stock   → notification-service (future)
ai.report.generated   → worklog-service (WebSocket push)
```

### Message Flow

```mermaid
sequenceDiagram
    participant U as User
    participant BOQ as BOQ Service
    participant Q as Celery/Redis
    participant AI as AI Service
    participant WS as WebSocket

    U->>BOQ: Upload Excel BOQ
    BOQ->>BOQ: Parse openpyxl + store tree
    BOQ->>Q: boq.imported
    Q->>AI: Detect structure + normalize
    AI->>BOQ: PATCH mapping suggestions
    BOQ->>WS: boq.import.progress
    WS->>U: Realtime update
```

## 4. Caching Strategy

| Layer | Key Pattern | TTL |
|-------|-------------|-----|
| Redis | `project:{id}:boq:tree` | 1h |
| Redis | `user:{id}:permissions` | 15m |
| Redis | `inventory:{wh}:stock` | 5m |
| CDN/MinIO | Presigned image URLs | 1h |

**Cache invalidation**: Event-driven on `*.updated` domain events.

## 5. File Storage Strategy

- **MinIO buckets**: `boq-files`, `worklog-images`, `ocr-documents`, `ai-reports`
- Upload flow: Client → Gateway → Service → MinIO (direct multipart)
- Image pipeline: compress (Pillow) → thumbnail → store metadata in PostgreSQL
- Max file size enforced at gateway (50MB Excel, 10MB image)

## 6. Scalability & Fault Tolerance

- **Horizontal scaling**: Stateless FastAPI replicas behind Nginx
- **Database**: Read replicas for reporting; partition `work_logs`, `audit_logs` by month
- **Queue**: Celery with Redis broker; retry 3x exponential backoff
- **Circuit breaker**: httpx timeout + fallback for AI calls
- **Idempotency**: `X-Idempotency-Key` header on inventory transactions

## 7. Security Architecture

```
Request → Nginx (TLS) → Gateway (rate limit) → JWT verify → RBAC check → Service
```

- **RBAC roles**: `admin`, `project_manager`, `site_engineer`, `warehouse_keeper`, `viewer`
- **Permissions**: resource-level (`project:read`, `boq:write`, `inventory:approve`)
- Audit log on all mutations (async to `audit_logs` table)

## 8. AI Architecture (Summary)

See [AI_ARCHITECTURE.md](./AI_ARCHITECTURE.md) for LangGraph multi-agent workflow.

## 9. Database Partitioning

| Table | Strategy |
|-------|----------|
| `work_logs` | RANGE BY `log_date` (monthly) |
| `audit_logs` | RANGE BY `created_at` (monthly) |
| `inventory_transactions` | HASH BY `warehouse_id` (optional at scale) |

## 10. Monitoring

- Prometheus metrics: `http_requests_total`, `celery_task_duration`, `ai_llm_tokens`
- Grafana dashboards: API latency, queue depth, inventory alerts
- LangFuse: LLM traces, prompt versions, cost per project
