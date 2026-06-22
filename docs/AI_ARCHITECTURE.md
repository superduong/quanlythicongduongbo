# AI Architecture

## Stack

- **LLM Providers**: OpenAI GPT-4o, Qwen, DeepSeek (configurable via env)
- **Orchestration**: LangChain + LangGraph
- **Vector DB**: Qdrant (collections per project)
- **Observability**: LangFuse (traces, prompt versioning)

## RAG Pipeline

```mermaid
flowchart LR
    Q[User Query] --> E[Embed Query]
    E --> R[Retrieve from Qdrant]
    R --> C[Context Builder]
    C --> LLM[LLM + Tools]
    LLM --> A[Answer]
    
    subgraph Ingestion
        BOQ[BOQ Items] --> CH[Chunk + Embed]
        WL[Work Logs] --> CH
        INV[Inventory Reports] --> CH
        CH --> QD[(Qdrant)]
    end
```

### Collections (Qdrant)

| Collection | Content |
|------------|---------|
| `boq_{project_id}` | BOQ item descriptions, norms |
| `worklogs_{project_id}` | Journal text summaries |
| `inventory_{project_id}` | Transaction narratives |

## Multi-Agent Workflow (LangGraph)

```mermaid
stateDiagram-v2
    [*] --> Router
    Router --> ProgressAgent: progress/delay
    Router --> MaterialAgent: inventory/forecast
    Router --> CostAgent: BOQ/cost
    Router --> RiskAgent: anomaly/risk
    Router --> ReportAgent: summary/report
    ProgressAgent --> Synthesizer
    MaterialAgent --> Synthesizer
    CostAgent --> Synthesizer
    RiskAgent --> Synthesizer
    ReportAgent --> Synthesizer
    Synthesizer --> [*]
```

### Agents & Tools

| Agent | Tools |
|-------|-------|
| **Progress Analysis** | `sql_query_progress`, `get_boq_completion`, `get_worklog_timeline` |
| **Material Analysis** | `sql_query_inventory`, `forecast_consumption`, `get_norm_usage` |
| **Cost Analysis** | `sql_query_boq_cost`, `compare_budget_actual` |
| **Risk Detection** | `detect_delay_risk`, `detect_inventory_anomaly` |
| **Reporting** | `aggregate_worklogs`, `generate_pdf_report` |

## BOQ AI Features

1. **Structure Detection**: LLM analyzes first 50 rows → column mapping JSON
2. **Name Normalization**: Batch embed + cluster similar work items
3. **Norm Mapping**: RAG against material norm database
4. **Anomaly Detection**: Statistical + LLM validation on quantities/prices

## Worklog AI Features

1. **Journal Generation**: Vision model + structured input → Vietnamese construction log
2. **OCR**: Tesseract/EasyOCR + LLM cleanup for scanned documents
3. **Progress from Images**: Vision analysis → suggested % completion
4. **Delay Detection**: Compare planned vs actual velocity

## Prompt Versioning

- Stored in LangFuse with tags: `boq-detect-v1`, `worklog-generate-v2`
- Environment variable `PROMPT_VERSION` selects active version

## BI Charts in Chat (Phase 1 — Semantic Layer)

Khi user hỏi câu có intent biểu đồ/thống kê, AI service **không** để LLM viết SQL. Thay vào đó:

1. `chart_intent.should_generate_chart()` phát hiện câu hỏi BI
2. Gọi `analytics-service` → `POST /analytics/resolve-chart`
3. Trả `ChatResponse` kèm `chart: ChartSpec` (ECharts option JSON)
4. Frontend render qua `ChatChart.tsx`

```mermaid
flowchart LR
    Q[Chat message] --> I{Chart intent?}
    I -->|yes| SL[Analytics Semantic Layer]
    I -->|no| LG[LangGraph agents]
    SL --> CH[ChartSpec + insight]
    LG --> TXT[Text answer]
```

Xem chi tiết: [ANALYTICS_ARCHITECTURE.md](./ANALYTICS_ARCHITECTURE.md)

## Structured Output

All AI endpoints return Pydantic-validated JSON:

```python
class BOQStructureDetection(BaseModel):
    columns: dict[str, str]  # excel_col -> field_name
    header_row: int
    data_start_row: int
    hierarchy_column: str | None
    confidence: float
```
