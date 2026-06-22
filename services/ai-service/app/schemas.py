from uuid import UUID
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    project_id: UUID | None = None
    session_id: UUID | None = None
    message: str
    stream: bool = False


class ChartSpecResponse(BaseModel):
    chart_type: str
    title: str
    metric_id: str
    echarts_option: dict
    rows: list[dict] = []
    insight: str | None = None


class ChatResponse(BaseModel):
    session_id: UUID
    message: str
    agent_used: str | None = None
    sources: list[dict] = []
    chart: ChartSpecResponse | None = None


class BOQDetectRequest(BaseModel):
    project_id: str
    import_id: str


class BOQStructureDetection(BaseModel):
    columns: dict[str, str]
    header_row: int = 1
    data_start_row: int = 2
    hierarchy_column: str | None = None
    confidence: float = Field(ge=0, le=1)


class WorklogGenerateRequest(BaseModel):
    project_id: str
    work_log_id: str
    image_urls: list[str] = []
    notes: str | None = None


class WorklogGenerateResponse(BaseModel):
    content: str
    progress_analysis: dict | None = None
    delay_warnings: list[str] = []
