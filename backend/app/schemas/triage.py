"""Triage structured output schemas."""

from enum import IntEnum

from pydantic import BaseModel, Field, field_validator


class UrgencyLevel(IntEnum):
    CRITICAL = 1
    URGENT = 2
    ROUTINE = 3


URGENCY_LABELS = {
    UrgencyLevel.CRITICAL: "CRITICAL",
    UrgencyLevel.URGENT: "URGENT",
    UrgencyLevel.ROUTINE: "ROUTINE",
}


class TriageOutput(BaseModel):
    """Structured output from the Triage Agent."""

    urgency_level: int = Field(..., ge=1, le=3)
    urgency_label: str
    recommended_specialty: str | None = None
    symptoms_summary: str
    reasoning: str
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    follow_up_questions: list[str] = Field(default_factory=list)
    red_flags: list[str] = Field(default_factory=list)
    requires_emergency_flow: bool = False
    safety_passed: bool = True

    @field_validator("urgency_label")
    @classmethod
    def validate_label(cls, v: str, info) -> str:
        level = info.data.get("urgency_level")
        if level and URGENCY_LABELS.get(UrgencyLevel(level)) != v:
            return URGENCY_LABELS[UrgencyLevel(level)]
        return v


class TriageResponse(BaseModel):
    triage: TriageOutput
    disclaimer: str
    next_actions: list[str] = Field(default_factory=list)
    agent_trace: list[str] = Field(default_factory=list)
