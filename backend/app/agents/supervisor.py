"""LangGraph multi-agent orchestrator."""

from typing import Literal

from langgraph.graph import END, StateGraph

from app.agents.doctor_discovery import doctor_discovery_agent_node
from app.agents.emergency_coordination import emergency_coordination_agent_node
from app.agents.hospital_discovery import hospital_discovery_agent_node
from app.agents.state import AgentState
from app.agents.triage import triage_agent_node


def supervisor_route(state: AgentState) -> Literal[
    "triage_agent",
    "hospital_discovery_agent",
    "doctor_discovery_agent",
    "emergency_coordination_agent",
] | type:
    if not state.get("triage_result"):
        return "triage_agent"

    triage = state["triage_result"]
    if triage.get("follow_up_questions") and state.get("awaiting_follow_up"):
        return "triage_agent"

    urgency = triage.get("urgency_level", 3)

    if urgency == 1:
        if state.get("emergency_packet"):
            return END
        if state.get("hospitals") and state.get("selected_hospital_id"):
            return "emergency_coordination_agent"
        if not state.get("hospitals"):
            return "hospital_discovery_agent"
        return END

    if urgency == 2:
        if not state.get("hospitals"):
            return "hospital_discovery_agent"
        if not state.get("doctors"):
            return "doctor_discovery_agent"
        return END

    if not state.get("doctors"):
        return "doctor_discovery_agent"
    return END


def build_orchestrator():
    graph = StateGraph(AgentState)

    graph.add_node("triage_agent", triage_agent_node)
    graph.add_node("hospital_discovery_agent", hospital_discovery_agent_node)
    graph.add_node("doctor_discovery_agent", doctor_discovery_agent_node)
    graph.add_node("emergency_coordination_agent", emergency_coordination_agent_node)

    graph.set_conditional_entry_point(supervisor_route)
    graph.add_conditional_edges("triage_agent", supervisor_route)
    graph.add_conditional_edges("hospital_discovery_agent", supervisor_route)
    graph.add_conditional_edges("doctor_discovery_agent", supervisor_route)
    graph.add_conditional_edges("emergency_coordination_agent", supervisor_route)

    return graph.compile()


_orchestrator = None


def get_orchestrator():
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = build_orchestrator()
    return _orchestrator


async def run_conversation_turn(state: AgentState) -> AgentState:
    """Execute one conversation turn through the agent graph."""
    orchestrator = get_orchestrator()
    result = await orchestrator.ainvoke(state)
    return result
