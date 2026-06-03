"""LangGraph shared agent state."""

from typing import Annotated, TypedDict

from langgraph.graph.message import add_messages


class AgentState(TypedDict, total=False):
    conversation_id: str
    patient_id: str
    messages: Annotated[list, add_messages]
    patient_profile: dict
    triage_result: dict | None
    urgency_level: int | None
    recommended_specialty: str | None
    hospitals: list[dict]
    doctors: list[dict]
    selected_hospital_id: str | None
    emergency_packet: dict | None
    booking_request: dict | None
    awaiting_follow_up: bool
    next_agent: str | None
    final_response: str | None
    agent_trace: list[str]
