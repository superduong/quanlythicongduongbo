"""Rule-based assistant when LLM is unavailable (no quota / no API key)."""

import json
import re

from app.agents.tools import (
    detect_delay_risk,
    get_worklog_timeline,
    sql_query_inventory,
    sql_query_progress,
)


def route_message(message: str) -> str:
    m = message.lower()
    if any(k in m for k in ("chậm", "tiến độ", "trễ", "hoàn thành", "khối lượng", "bê tông")):
        return "progress"
    if any(k in m for k in ("vật tư", "kho", "thiếu", "xi măng", "cát", "nhựa", "thép")):
        return "material"
    if any(k in m for k in ("chi phí", "định mức", "vượt", "ngân sách", "boq")):
        return "cost"
    if any(k in m for k in ("rủi ro", "bất thường", "cảnh báo")):
        return "risk"
    if any(k in m for k in ("báo cáo", "tổng hợp", "nhật ký", "tuần", "tháng")):
        return "report"
    return "progress"


def run_fallback_assistant(project_id: str, message: str, context: str = "") -> dict:
    route = route_message(message)
    pid = project_id or "demo"

    if route == "progress" or "chậm" in message.lower():
        progress = sql_query_progress.invoke({"project_id": pid})
        risks = detect_delay_risk.invoke({"project_id": pid})
        delayed = risks.get("risks", [])
        lines = [
            "## Phân tích tiến độ (dữ liệu hệ thống)",
            f"- Tiến độ tổng dự án: **{progress.get('completed_pct', 0)}%**",
            f"- Tổng hạng mục BOQ: {progress.get('total_items', 0)}",
            f"- Hạng mục có nguy cơ chậm: {progress.get('delayed_items', 0)}",
            "",
        ]
        if delayed:
            lines.append("### Hạng mục đang chậm tiến độ:")
            for r in delayed:
                lines.append(
                    f"- **{r.get('item')}**: kế hoạch {r.get('planned_pct')}%, "
                    f"thực tế {r.get('actual_pct')}% — mức rủi ro: {r.get('risk_level')}"
                )
        else:
            lines.append("Không phát hiện hạng mục chậm nghiêm trọng trong dữ liệu mẫu.")
        if context:
            lines.extend(["", "### Context bổ sung", context[:500]])
        return {"answer": "\n".join(lines), "agent_used": "progress (offline)"}

    if route == "material":
        inv = sql_query_inventory.invoke({"project_id": pid, "days": 7})
        low = inv.get("low_stock_materials", [])
        lines = ["## Dự báo vật tư 7 ngày tới", ""]
        for m in low:
            lines.append(
                f"- **{m['name']}**: tồn {m['current']} {m['unit']}, "
                f"cần {m['required']} {m['unit']} → **thiếu {m['required'] - m['current']} {m['unit']}**"
            )
        return {"answer": "\n".join(lines), "agent_used": "material (offline)"}

    if route == "report":
        timeline = get_worklog_timeline.invoke({"project_id": pid, "days": 7})
        return {
            "answer": (
                f"## Tổng hợp nhật ký tuần này\n\n"
                f"- Số nhật ký: {timeline.get('logs_count', 0)}\n"
                f"- Tóm tắt: {timeline.get('summary', 'Chưa có dữ liệu')}"
            ),
            "agent_used": "report (offline)",
        }

    progress = sql_query_progress.invoke({"project_id": pid})
    return {
        "answer": (
            f"Tôi đang chạy ở chế độ **offline** (không gọi OpenAI). "
            f"Dự án hiện hoàn thành {progress.get('completed_pct')}%.\n\n"
            f"Câu hỏi của bạn: _{message}_\n\n"
            "Để dùng LLM đầy đủ, cấu hình OPENAI_API_KEY có quota hoặc DEEPSEEK_API_KEY trong .env."
        ),
        "agent_used": route + " (offline)",
    }
