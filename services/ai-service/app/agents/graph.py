"""LangGraph multi-agent orchestration for project assistant."""

from typing import Annotated, Literal, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages

from app.services.llm import get_llm


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    project_id: str
    route: str
    context: str
    final_answer: str


ROUTER_PROMPT = """Phân loại câu hỏi vào một trong các agent:
- progress: tiến độ, chậm tiến độ, hoàn thành khối lượng
- material: vật tư, kho, thiếu hàng, tiêu hao
- cost: chi phí, định mức, vượt ngân sách
- risk: rủi ro, bất thường, cảnh báo
- report: báo cáo, tổng hợp, nhật ký tuần/tháng

Chỉ trả về một từ: progress, material, cost, risk, hoặc report."""


AGENT_PROMPTS = {
    "progress": "Bạn là chuyên gia phân tích tiến độ thi công đường bộ. Trả lời dựa trên context.",
    "material": "Bạn là chuyên gia quản lý vật tư công trình. Phân tích tồn kho và dự báo.",
    "cost": "Bạn là chuyên gia phân tích chi phí BOQ và định mức.",
    "risk": "Bạn là chuyên gia phát hiện rủi ro thi công.",
    "report": "Bạn là chuyên gia tổng hợp báo cáo nhật ký thi công.",
}


def router_node(state: AgentState) -> AgentState:
    llm = get_llm()
    last_msg = state["messages"][-1].content if state["messages"] else ""
    response = llm.invoke([
        SystemMessage(content=ROUTER_PROMPT),
        HumanMessage(content=last_msg),
    ])
    route = response.content.strip().lower()
    if route not in AGENT_PROMPTS:
        route = "progress"
    return {**state, "route": route}


def agent_node(state: AgentState) -> AgentState:
    llm = get_llm()
    route = state.get("route", "progress")
    system = AGENT_PROMPTS.get(route, AGENT_PROMPTS["progress"])
    context = state.get("context", "Không có dữ liệu context.")

    response = llm.invoke([
        SystemMessage(content=f"{system}\n\nContext:\n{context}"),
        *state["messages"],
    ])
    return {**state, "final_answer": response.content, "messages": state["messages"] + [response]}


def synthesizer_node(state: AgentState) -> AgentState:
    return state


def build_agent_graph():
    graph = StateGraph(AgentState)
    graph.add_node("router", router_node)
    graph.add_node("agent", agent_node)
    graph.add_node("synthesizer", synthesizer_node)

    graph.set_entry_point("router")
    graph.add_edge("router", "agent")
    graph.add_edge("agent", "synthesizer")
    graph.add_edge("synthesizer", END)

    return graph.compile()


_agent_graph = None


def get_agent_graph():
    global _agent_graph
    if _agent_graph is None:
        _agent_graph = build_agent_graph()
    return _agent_graph


async def run_assistant(project_id: str, message: str, context: str = "") -> dict:
    from app.agents.fallback import run_fallback_assistant
    from app.services.llm import is_llm_available

    if not is_llm_available():
        return run_fallback_assistant(project_id, message, context)

    try:
        graph = get_agent_graph()
        result = await graph.ainvoke({
            "messages": [HumanMessage(content=message)],
            "project_id": project_id,
            "route": "",
            "context": context,
            "final_answer": "",
        })
        return {
            "answer": result.get("final_answer", ""),
            "agent_used": result.get("route", "progress"),
        }
    except Exception as e:
        err = str(e).lower()
        if "quota" in err or "429" in err or "api_key" in err or "authentication" in err:
            result = run_fallback_assistant(project_id, message, context)
            result["answer"] = (
                "⚠️ _OpenAI hết quota / key không hợp lệ — đang trả lời bằng dữ liệu hệ thống._\n\n"
                + result["answer"]
            )
            return result
        raise
