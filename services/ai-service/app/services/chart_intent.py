"""Detect BI/chart requests in chat messages."""

CHART_KEYWORDS = (
    "biểu đồ", "bieu do", "chart", "vẽ biểu đồ", "thống kê", "thong ke",
    "so sánh", "dashboard", "báo cáo biểu đồ", "visualize", "plot",
)

BI_PATTERNS = (
    "theo hạng mục",
    "theo tháng",
    "theo tuần",
    "xu hướng",
    "phân bổ",
    "tỷ lệ",
)


def should_generate_chart(message: str) -> bool:
    q = message.lower().strip()
    if any(k in q for k in CHART_KEYWORDS):
        return True
    if any(p in q for p in BI_PATTERNS):
        return True
    # Implicit chart: progress/material questions with analytical intent
    analytical = any(w in q for w in ("tiến độ", "vật tư", "chậm", "chi phí", "kho"))
    question = any(w in q for w in ("nào", "bao nhiêu", "so sánh", "theo", "tổng"))
    return analytical and question
