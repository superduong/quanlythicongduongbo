# API Design

Base URL: `https://api.example.com/v1` (via API Gateway)

## Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Register user |
| POST | `/auth/login` | Login → access + refresh JWT |
| POST | `/auth/refresh` | Refresh access token |
| GET | `/auth/me` | Current user profile |
| GET | `/auth/users` | List users (admin) |

## BOQ Module

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/projects/{id}/boq/upload` | Upload Excel (multipart) |
| GET | `/projects/{id}/boq/import/{job_id}/status` | Import job status |
| GET | `/projects/{id}/boq/items` | Tree items (paginated, filter) |
| GET | `/projects/{id}/boq/items/stream` | SSE stream large BOQ |
| GET | `/projects/{id}/boq/items/{item_id}` | Single item |
| PATCH | `/projects/{id}/boq/items/{item_id}` | Update item |
| POST | `/projects/{id}/boq/ai/detect-structure` | AI structure detection |
| POST | `/projects/{id}/boq/ai/normalize` | AI normalize names |
| POST | `/projects/{id}/boq/ai/map-norms` | AI material norm mapping |

**Query params**: `?parent_id=&level=&search=&page=1&size=50`

## Worklog Module

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/projects/{id}/worklogs` | Create daily log |
| GET | `/projects/{id}/worklogs` | List (date range filter) |
| GET | `/projects/{id}/worklogs/{log_id}` | Detail + timeline |
| PATCH | `/projects/{id}/worklogs/{log_id}` | Update |
| POST | `/projects/{id}/worklogs/{log_id}/images` | Upload images |
| POST | `/projects/{id}/worklogs/{log_id}/progress` | Update BOQ progress % |
| POST | `/projects/{id}/worklogs/ai/generate` | AI generate journal |
| GET | `/projects/{id}/worklogs/reports/weekly` | Weekly summary |

**WebSocket**: `ws://gateway/ws/projects/{id}?token=`

Events: `worklog.created`, `progress.updated`, `ai.report.ready`

## Inventory Module

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/warehouses` | List warehouses |
| POST | `/warehouses` | Create warehouse |
| GET | `/materials` | Materials catalog |
| POST | `/inventory/transactions` | In/Out/Transfer |
| GET | `/inventory/transactions` | History (filter) |
| GET | `/inventory/stock/{warehouse_id}` | Current stock |
| GET | `/equipment` | Equipment list |
| POST | `/inventory/ai/forecast` | 7-day material forecast |
| POST | `/inventory/ai/anomaly-check` | Detect abnormal loss |

## Analytics (Semantic Layer)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/analytics/metrics` | List registered BI metrics |
| POST | `/analytics/query` | Execute metric → rows |
| POST | `/analytics/chart` | Metric + chart type → ECharts spec |
| POST | `/analytics/resolve-chart` | NL question → chart (AI entry point) |

**Chart request body** (`/analytics/chart`):

```json
{
  "metric": "boq_progress_by_category",
  "project_id": "00000000-0000-0000-0000-000000000001",
  "chart_type": "bar"
}
```

**Chat response** (`/ai/chat`) may include:

```json
{
  "message": "## Tiến độ BOQ theo hạng mục\n\n...",
  "agent_used": "bi-analytics",
  "chart": {
    "chart_type": "bar",
    "title": "Tiến độ BOQ theo hạng mục",
    "metric_id": "boq_progress_by_category",
    "echarts_option": {},
    "insight": "..."
  }
}
```

## AI Assistant

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/ai/chat` | Chat with project context (+ optional `chart`) |
| POST | `/ai/chat/stream` | SSE streaming response |
| GET | `/ai/sessions/{session_id}` | Chat history |
| POST | `/ai/reports/generate` | Trigger report agent |
| GET | `/ai/reports/{report_id}` | Get AI report |

## Common Response Format

```json
{
  "success": true,
  "data": {},
  "meta": {
    "page": 1,
    "size": 50,
    "total": 1200
  },
  "errors": null
}
```

## Error Codes

| Code | HTTP | Meaning |
|------|------|---------|
| `AUTH_INVALID` | 401 | Invalid/expired token |
| `PERMISSION_DENIED` | 403 | RBAC failure |
| `RESOURCE_NOT_FOUND` | 404 | |
| `VALIDATION_ERROR` | 422 | Pydantic validation |
| `RATE_LIMITED` | 429 | Too many requests |
| `IMPORT_FAILED` | 400 | BOQ parse error |
