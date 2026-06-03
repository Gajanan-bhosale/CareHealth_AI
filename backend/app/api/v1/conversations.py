"""Conversation and triage endpoints."""

from uuid import uuid4

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.agents.supervisor import run_conversation_turn
from app.core.config import get_settings
from app.schemas.triage import TriageOutput, TriageResponse

router = APIRouter()

# In-memory store for MVP scaffold — replace with PostgreSQL
_conversations: dict[str, dict] = {}


class StartConversationResponse(BaseModel):
    conversation_id: str
    status: str
    disclaimer: str


class MessageRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=4000)


class MessageResponse(BaseModel):
    message_id: str
    role: str
    content: str
    triage: TriageOutput | None = None
    next_actions: list[str] = Field(default_factory=list)
    agent_trace: list[str] = Field(default_factory=list)


@router.post("", response_model=StartConversationResponse)
async def start_conversation():
    settings = get_settings()
    conv_id = str(uuid4())
    _conversations[conv_id] = {
        "id": conv_id,
        "status": "active",
        "messages": [],
        "patient_profile": {
            "full_name": "Patient",
            "age": None,
            "phone": None,
        },
    }
    return StartConversationResponse(
        conversation_id=conv_id,
        status="active",
        disclaimer=settings.MEDICAL_DISCLAIMER,
    )


@router.post("/{conversation_id}/messages", response_model=MessageResponse)
async def send_message(conversation_id: str, body: MessageRequest):
    if conversation_id not in _conversations:
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail="Conversation not found")

    conv = _conversations[conversation_id]
    conv["messages"].append({"role": "user", "content": body.content})

    state = {
        "conversation_id": conversation_id,
        "patient_id": "demo",
        "messages": conv["messages"],
        "patient_profile": conv.get("patient_profile", {}),
        "agent_trace": [],
    }

    result = await run_conversation_turn(state)

    assistant_content = result.get("final_response", "I'm here to help you navigate to appropriate care.")
    conv["messages"].append({"role": "assistant", "content": assistant_content})
    if result.get("triage_result"):
        conv["triage_result"] = result["triage_result"]
    if result.get("hospitals"):
        conv["hospitals"] = result["hospitals"]

    triage = None
    next_actions: list[str] = []
    if result.get("triage_result"):
        triage = TriageOutput(**result["triage_result"])
        if triage.urgency_level == 1:
            next_actions = ["select_hospital", "call_emergency_services"]
        elif triage.urgency_level == 3:
            next_actions = ["view_doctors", "book_appointment"]
        else:
            next_actions = ["view_hospitals", "book_same_day"]

    return MessageResponse(
        message_id=str(uuid4()),
        role="assistant",
        content=assistant_content,
        triage=triage,
        next_actions=next_actions,
        agent_trace=result.get("agent_trace", []),
    )


@router.get("/{conversation_id}/triage", response_model=TriageResponse | None)
async def get_triage(conversation_id: str):
    conv = _conversations.get(conversation_id)
    if not conv or not conv.get("triage_result"):
        return None
    settings = get_settings()
    triage = TriageOutput(**conv["triage_result"])
    return TriageResponse(
        triage=triage,
        disclaimer=settings.MEDICAL_DISCLAIMER,
        next_actions=["select_hospital"] if triage.urgency_level == 1 else ["book_appointment"],
        agent_trace=[],
    )
