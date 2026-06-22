"""Build ECharts option JSON from semantic query results."""

from typing import Any

from app.services.registry import MetricDefinition

GOLD = "#C9A227"
PRIMARY = "#5B5FC7"


def _fmt_number(v: Any) -> str:
    try:
        n = float(v)
        if n >= 1_000_000_000:
            return f"{n/1e9:.1f} tỷ"
        if n >= 1_000_000:
            return f"{n/1e6:.1f} tr"
        if n >= 1_000:
            return f"{n/1e3:.1f}k"
        return f"{n:.1f}"
    except (TypeError, ValueError):
        return str(v)


def build_chart(
    metric: MetricDefinition,
    rows: list[dict[str, Any]],
    chart_type: str = "auto",
) -> dict[str, Any]:
    if not rows:
        return _empty_chart(metric.label)

    ct = chart_type if chart_type != "auto" else metric.default_chart

    if metric.id == "delayed_work_items":
        return _delayed_bar(metric.label, rows)
    if metric.id == "boq_progress_by_category":
        return _category_bar(metric.label, rows, "avg_progress_pct", "% tiến độ")
    if metric.id == "boq_cost_by_category":
        return _pie_chart(metric.label, rows, "category", "total_amount")
    if metric.id == "material_stock_status":
        return _material_bar(metric.label, rows)
    if metric.id == "project_kpi":
        return _kpi_bar(metric.label, rows)

    if ct == "pie":
        dim = metric.dimensions[0] if metric.dimensions else list(rows[0].keys())[0]
        measure = metric.measures[0] if metric.measures else list(rows[0].keys())[-1]
        return _pie_chart(metric.label, rows, dim, measure)

    dim = metric.dimensions[0] if metric.dimensions else list(rows[0].keys())[0]
    measure = metric.measures[0] if metric.measures else list(rows[0].keys())[-1]
    return _category_bar(metric.label, rows, measure, measure, dim)


def _empty_chart(title: str) -> dict[str, Any]:
    return {
        "title": {"text": title, "left": "center", "textStyle": {"fontSize": 14}},
        "graphic": {
            "type": "text",
            "left": "center",
            "top": "middle",
            "style": {"text": "Không có dữ liệu", "fill": "#999", "fontSize": 14},
        },
    }


def _category_bar(title: str, rows: list, value_key: str, series_name: str, label_key: str = "category") -> dict:
    labels = [str(r.get(label_key, ""))[:40] for r in rows]
    values = [float(r.get(value_key, 0) or 0) for r in rows]
    return {
        "title": {"text": title, "left": "left", "textStyle": {"fontSize": 14, "fontWeight": 600}},
        "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
        "grid": {"left": "3%", "right": "4%", "bottom": "3%", "containLabel": True},
        "xAxis": {"type": "category", "data": labels, "axisLabel": {"rotate": 25, "fontSize": 11}},
        "yAxis": {"type": "value", "name": series_name},
        "series": [{
            "name": series_name,
            "type": "bar",
            "data": values,
            "itemStyle": {"color": PRIMARY, "borderRadius": [4, 4, 0, 0]},
            "label": {"show": True, "position": "top", "formatter": "{c}"},
        }],
    }


def _delayed_bar(title: str, rows: list) -> dict:
    labels = [str(r.get("work_item", ""))[:35] for r in rows]
    actual = [float(r.get("actual_pct", 0) or 0) for r in rows]
    planned = [float(r.get("planned_pct", 0) or 0) for r in rows]
    return {
        "title": {"text": title, "left": "left", "textStyle": {"fontSize": 14, "fontWeight": 600}},
        "tooltip": {"trigger": "axis"},
        "legend": {"data": ["Kế hoạch %", "Thực tế %"], "bottom": 0},
        "grid": {"left": "3%", "right": "4%", "bottom": "12%", "containLabel": True},
        "xAxis": {"type": "category", "data": labels, "axisLabel": {"rotate": 30, "fontSize": 10}},
        "yAxis": {"type": "value", "max": 100, "name": "%"},
        "series": [
            {"name": "Kế hoạch %", "type": "bar", "data": planned, "itemStyle": {"color": "#94a3b8"}},
            {"name": "Thực tế %", "type": "bar", "data": actual, "itemStyle": {"color": "#ef4444", "borderRadius": [4, 4, 0, 0]}},
        ],
    }


def _material_bar(title: str, rows: list) -> dict:
    labels = [str(r.get("material_name", "")) for r in rows]
    stock = [float(r.get("stock_qty", 0) or 0) for r in rows]
    minimum = [float(r.get("min_stock", 0) or 0) for r in rows]
    colors = [
        "#ef4444" if r.get("status") == "critical" else "#f59e0b" if r.get("status") == "warning" else "#22c55e"
        for r in rows
    ]
    return {
        "title": {"text": title, "left": "left", "textStyle": {"fontSize": 14, "fontWeight": 600}},
        "tooltip": {"trigger": "axis"},
        "legend": {"data": ["Tồn kho", "Tối thiểu"], "bottom": 0},
        "grid": {"left": "3%", "right": "4%", "bottom": "12%", "containLabel": True},
        "xAxis": {"type": "category", "data": labels, "axisLabel": {"rotate": 20, "fontSize": 10}},
        "yAxis": {"type": "value"},
        "series": [
            {"name": "Tồn kho", "type": "bar", "data": stock, "itemStyle": {"color": GOLD, "borderRadius": [4, 4, 0, 0]}},
            {"name": "Tối thiểu", "type": "line", "data": minimum, "itemStyle": {"color": "#ef4444"}, "lineStyle": {"type": "dashed"}},
        ],
    }


def _pie_chart(title: str, rows: list, label_key: str, value_key: str) -> dict:
    data = [{"name": str(r.get(label_key, "")), "value": float(r.get(value_key, 0) or 0)} for r in rows]
    return {
        "title": {"text": title, "left": "left", "textStyle": {"fontSize": 14, "fontWeight": 600}},
        "tooltip": {"trigger": "item", "formatter": "{b}: {c}"},
        "legend": {"orient": "vertical", "left": "left", "top": "middle", "textStyle": {"fontSize": 10}},
        "series": [{
            "type": "pie",
            "radius": ["40%", "70%"],
            "center": ["60%", "50%"],
            "data": data,
            "emphasis": {"itemStyle": {"shadowBlur": 10, "shadowOffsetX": 0}},
            "label": {"formatter": "{b}\n{d}%"},
        }],
    }


def _kpi_bar(title: str, rows: list) -> dict:
    if not rows:
        return _empty_chart(title)
    r = rows[0]
    labels = ["Tiến độ %", "Hạng mục chậm", "Cảnh báo VT", "Hạng mục BOQ"]
    values = [
        float(r.get("progress_pct", 0) or 0),
        float(r.get("delayed_items", 0) or 0),
        float(r.get("material_alerts", 0) or 0),
        float(r.get("boq_items", 0) or 0),
    ]
    return {
        "title": {"text": f"{title}: {r.get('name', '')}", "left": "left", "textStyle": {"fontSize": 14}},
        "tooltip": {"trigger": "axis"},
        "xAxis": {"type": "category", "data": labels},
        "yAxis": {"type": "value"},
        "series": [{"type": "bar", "data": values, "itemStyle": {"color": PRIMARY, "borderRadius": [4, 4, 0, 0]}}],
    }


def build_insight(metric_id: str, rows: list[dict]) -> str:
    if not rows:
        return "Không có dữ liệu phù hợp để phân tích."
    if metric_id == "delayed_work_items":
        top = rows[0]
        return (
            f"Hạng mục chậm nhất: **{top.get('work_item')}** "
            f"(thực tế {top.get('actual_pct')}%, kế hoạch {top.get('planned_pct')}%)."
        )
    if metric_id == "material_stock_status":
        critical = [r for r in rows if r.get("status") == "critical"]
        if critical:
            names = ", ".join(r["material_name"] for r in critical[:3])
            return f"Có {len(critical)} vật tư dưới mức tối thiểu: {names}."
        return "Tồn kho vật tư đang ở mức an toàn."
    if metric_id == "boq_progress_by_category":
        lowest = min(rows, key=lambda r: float(r.get("avg_progress_pct", 0) or 0))
        return f"Hạng mục chậm nhất: **{lowest.get('category')}** ({lowest.get('avg_progress_pct')}%)."
    return f"Truy vấn **{metric_id}** trả về {len(rows)} dòng dữ liệu."
