"""Triage Agent — symptom analysis and urgency classification."""

import json

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from app.agents.state import AgentState
from app.core.config import get_settings
from app.schemas.triage import URGENCY_LABELS, TriageOutput, UrgencyLevel
from app.services.safety import check_red_flags, rule_based_urgency, validate_agent_output

TRIAGE_SYSTEM_PROMPT = """You are the Triage Agent for CareHealth AI, a healthcare NAVIGATION assistant.

STRICT RULES:
- NEVER diagnose diseases (do not say "you have X").
- NEVER prescribe medications or dosages.
- DO classify urgency level 1 (CRITICAL), 2 (URGENT), or 3 (ROUTINE).
- DO recommend appropriate medical specialty for navigation.
- DO ask follow-up questions when information is insufficient.
- DO provide transparent, non-alarmist reasoning.
- For ambiguous chest pain, ask: age, heart disease history, breathing difficulty, duration.

LEVEL 1 CRITICAL: chest pain, stroke symptoms, severe breathing issues, major trauma, heavy bleeding, loss of consciousness.
LEVEL 2 URGENT: severe abdominal pain, high fever, serious infection signs.
LEVEL 3 ROUTINE: chronic issues, skin conditions, follow-ups.

Respond ONLY with valid JSON matching this schema:
{
  "urgency_level": 1|2|3,
  "urgency_label": "CRITICAL"|"URGENT"|"ROUTINE",
  "recommended_specialty": "string or null",
  "symptoms_summary": "string",
  "reasoning": "string",
  "confidence_score": 0.0-1.0,
  "follow_up_questions": ["string"],
  "red_flags": ["string"],
  "requires_emergency_flow": boolean,
  "safety_passed": true
}
"""


async def triage_agent_node(state: AgentState) -> dict:
    settings = get_settings()
    messages = state.get("messages", [])
    last_user = ""
    for m in reversed(messages):
        if isinstance(m, dict) and m.get("role") == "user":
            last_user = m.get("content", "")
            break
        if hasattr(m, "type") and m.type == "human":
            last_user = m.content
            break

    red_flags = check_red_flags(last_user)
    fallback_level = rule_based_urgency(last_user)

    profile = state.get("patient_profile") or {}
    profile_ctx = f"Patient: age={profile.get('age')}, chronic={profile.get('chronic_diseases')}"

    triage_result: TriageOutput | None = None

    if settings.OPENAI_API_KEY:
        llm = ChatOpenAI(model=settings.OPENAI_MODEL, temperature=0.1, api_key=settings.OPENAI_API_KEY)
        response = await llm.ainvoke(
            [
                SystemMessage(content=TRIAGE_SYSTEM_PROMPT),
                HumanMessage(content=f"{profile_ctx}\n\nPatient says: {last_user}"),
            ]
        )
        try:
            raw = json.loads(response.content)
            triage_result = TriageOutput(**raw)
        except (json.JSONDecodeError, ValueError):
            triage_result = None

    if triage_result is None:
        level = fallback_level or 3
        triage_result = TriageOutput(
            urgency_level=level,
            urgency_label=URGENCY_LABELS[UrgencyLevel(level)],
            recommended_specialty=_specialty_for_level(level, last_user),
            symptoms_summary=last_user[:500],
            reasoning="Assessment based on reported symptoms and safety rules. Please consult a licensed provider.",
            confidence_score=0.75 if fallback_level else 0.55,
            follow_up_questions=_default_follow_ups(last_user) if not fallback_level else [],
            red_flags=red_flags,
            requires_emergency_flow=level == 1,
        )

    if triage_result.confidence_score < settings.TRIAGE_CONFIDENCE_THRESHOLD and not triage_result.follow_up_questions:
        triage_result.follow_up_questions = _default_follow_ups(last_user)

    combined_text = f"{triage_result.reasoning} {triage_result.symptoms_summary}"
    safe, violations = validate_agent_output(combined_text)
    if not safe:
        triage_result.safety_passed = False
        triage_result.follow_up_questions = [
            "Can you describe your symptoms in more detail for safe navigation assistance?"
        ]

    trace = state.get("agent_trace", []) + ["triage_agent"]
    response_text = _format_triage_response(triage_result, settings.MEDICAL_DISCLAIMER)

    return {
        "triage_result": triage_result.model_dump(),
        "urgency_level": triage_result.urgency_level,
        "recommended_specialty": triage_result.recommended_specialty,
        "awaiting_follow_up": bool(triage_result.follow_up_questions),
        "final_response": response_text,
        "agent_trace": trace,
    }


def _specialty_for_level(level: int, text: str) -> str:
    text_l = text.lower()
    if "chest" in text_l or "heart" in text_l:
        return "Cardiology"
    if "knee" in text_l or "joint" in text_l or "bone" in text_l:
        return "Orthopedics"
    if "skin" in text_l or "rash" in text_l:
        return "Dermatology"
    if level == 1:
        return "Emergency Medicine"
    return "General Medicine"


def _default_follow_ups(text: str) -> list[str]:
    text_l = text.lower()
    if "chest" in text_l:
        return [
            "What is your age?",
            "Do you have a history of heart disease?",
            "Are you experiencing breathing difficulty?",
            "How long have you had these symptoms?",
        ]
    return ["How long have you had these symptoms?", "Are the symptoms getting worse?"]


def _format_triage_response(triage: TriageOutput, disclaimer: str) -> str:
    lines = [
        f"**Urgency Level:** {triage.urgency_level} — {triage.urgency_label}",
        f"**Recommended specialty:** {triage.recommended_specialty or 'To be determined'}",
        "",
        triage.reasoning,
        "",
        f"*Confidence: {triage.confidence_score:.0%}*",
    ]
    if triage.follow_up_questions:
        lines.append("\n**To help you better, please answer:**")
        for i, q in enumerate(triage.follow_up_questions, 1):
            lines.append(f"{i}. {q}")
    if triage.urgency_level == 1:
        lines.insert(0, "⚠️ **This may be a medical emergency.** Please call your local emergency number if symptoms are severe.")
    lines.append(f"\n---\n*{disclaimer}*")
    return "\n".join(lines)
