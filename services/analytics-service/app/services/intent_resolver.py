"""Map natural language questions → semantic metric (Phase 1 rule-based)."""

from app.services.registry import load_registry

CHART_KEYWORDS = (
    "biểu đồ", "bieu do", "chart", "vẽ", "ve ", "thống kê", "thong ke",
    "so sánh", "so sanh", "xu hướng", "dashboard", "báo cáo biểu đồ",
)

METRIC_RULES: list[tuple[tuple[str, ...], str, str]] = [
    (("chậm", "trễ", "delay", "cham"), "delayed_work_items", "bar"),
    (("vật tư", "kho", "tồn kho", "thiếu", "xi măng", "cát", "nhựa"), "material_stock_status", "bar"),
    (("chi phí", "thành tiền", "giá trị", "boq", "ngân sách"), "boq_cost_by_category", "pie"),
    (("kpi", "tổng quan", "overview", "dashboard"), "project_kpi", "bar"),
    (("tiến độ", "progress", "hoàn thành", "khối lượng"), "boq_progress_by_category", "bar"),
]


def is_chart_request(question: str) -> bool:
    q = question.lower()
    return any(k in q for k in CHART_KEYWORDS) or any(
        k in q for k in ("tiến độ", "vật tư", "chậm", "thống kê")
    ) and any(w in q for w in ("bao nhiêu", "nào", "theo", "so sánh", "vẽ", "chart", "biểu đồ"))


def resolve_metric(question: str) -> tuple[str, str]:
    """Return (metric_id, chart_type)."""
    q = question.lower()
    for keywords, metric_id, chart_type in METRIC_RULES:
        if any(k in q for k in keywords):
            if metric_id in load_registry():
                return metric_id, chart_type
    return "boq_progress_by_category", "bar"
