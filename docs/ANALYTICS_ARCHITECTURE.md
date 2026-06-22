# Analytics Architecture — Semantic Layer (Phase 1)

## Mục tiêu

Cho phép AI Assistant trả lời câu hỏi BI bằng **biểu đồ ECharts** trong chat, không cho LLM viết SQL tự do.

```
User question → AI intent → Analytics Service (metric registry) → PostgreSQL views → chart_spec JSON → Frontend ECharts
```

## Thành phần

| Layer | Vai trò |
|-------|---------|
| **analytics schema (PG)** | Views tổng hợp: tiến độ BOQ, hạng mục chậm, kho vật tư, KPI dự án |
| **metrics/registry.yaml** | Định nghĩa metric: SQL template, dimensions, measures, chart mặc định |
| **analytics-service :8006** | API semantic layer: `/metrics`, `/query`, `/chart`, `/resolve-chart` |
| **ai-service** | Phát hiện intent BI → gọi `POST /analytics/resolve-chart` → trả `chart` trong `ChatResponse` |
| **frontend** | `ChatChart.tsx` render `echarts_option` từ API |

## Luồng Phase 1

```mermaid
sequenceDiagram
    participant U as User
    participant FE as Next.js Chat
    participant GW as API Gateway
    participant AI as AI Service
    participant AN as Analytics Service
    participant DB as PostgreSQL

    U->>FE: "Vẽ biểu đồ tiến độ theo hạng mục"
    FE->>GW: POST /ai/chat
    GW->>AI: forward + JWT
    AI->>AI: should_generate_chart()
    AI->>AN: POST /analytics/resolve-chart
    AN->>AN: resolve_metric(question)
    AN->>DB: execute metric SQL (view)
    AN->>AN: build_chart() → ECharts option
    AN-->>AI: ChartSpec
    AI-->>FE: message + chart
    FE->>FE: ChatChart (ECharts)
```

## Metric Registry

File: `services/analytics-service/metrics/registry.yaml`

| Metric ID | Mô tả | Chart mặc định |
|-----------|--------|----------------|
| `boq_progress_by_category` | Tiến độ TB theo hạng mục BOQ | bar |
| `delayed_work_items` | Hạng mục chậm tiến độ | bar |
| `material_stock_status` | Tồn kho vs mức tối thiểu | bar |
| `boq_cost_by_category` | Chi phí BOQ theo hạng mục | pie |
| `project_kpi` | KPI tổng hợp dự án | bar |

Mỗi metric có:
- `sql`: truy vấn view trong schema `analytics`
- `dimensions` / `measures`: metadata cho UI & LLM
- `default_chart`: bar | pie | line

## API Endpoints

Base: `/analytics` (qua gateway `http://localhost:8000/analytics`)

| Method | Path | Mô tả |
|--------|------|--------|
| GET | `/metrics` | Danh sách metric đã đăng ký |
| POST | `/query` | Chạy metric → rows JSON |
| POST | `/chart` | Metric + chart_type → `ChartSpec` |
| POST | `/resolve-chart` | Câu hỏi NL → metric + chart (entry point cho AI) |

### ChartSpec response

```json
{
  "chart_type": "bar",
  "title": "Tiến độ BOQ theo hạng mục",
  "metric_id": "boq_progress_by_category",
  "echarts_option": { "xAxis": {}, "yAxis": {}, "series": [] },
  "rows": [],
  "insight": "Hạng mục III. Mặt đường có tiến độ thấp nhất (15%)."
}
```

## Database Views

`database/analytics_views.sql` tạo schema `analytics` với các view:

- `v_boq_progress_by_category`
- `v_delayed_work_items`
- `v_material_stock_status`
- `v_project_kpi`

Demo data: `database/seed_demo_analytics.sql` (project `00000000-0000-0000-0000-000000000001`).

## Intent Resolution (Phase 1)

Rule-based trong `intent_resolver.py` — map từ khóa tiếng Việt/Anh → metric.

Phase 2 (kế hoạch): LLM chọn metric từ registry + validate schema.

## Bảo mật

- Tất cả endpoint analytics yêu cầu JWT (giống các service khác).
- SQL chỉ chạy từ registry — không nhận raw SQL từ client/LLM.

## Chạy thử

```bash
./scripts/start-chatbot.sh
cd frontend && npm install && npm run dev
# Login → AI Assistant → "Vẽ biểu đồ tiến độ theo hạng mục"
```

Hoặc gọi trực tiếp (cần token):

```bash
curl -X POST http://localhost:8000/analytics/resolve-chart \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question":"Vẽ biểu đồ hạng mục chậm tiến độ","project_id":"00000000-0000-0000-0000-000000000001"}'
```
