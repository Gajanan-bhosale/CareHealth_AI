"""Emergency Coordination Agent."""

from app.agents.state import AgentState
from app.schemas.emergency import EmergencyPacket


async def emergency_coordination_agent_node(state: AgentState) -> dict:
    profile = state.get("patient_profile") or {}
    triage = state.get("triage_result") or {}
    hospitals = state.get("hospitals") or []
    selected_id = state.get("selected_hospital_id") or (hospitals[0]["id"] if hospitals else None)

    selected = next((h for h in hospitals if h["id"] == selected_id), hospitals[0] if hospitals else {})
    eta = selected.get("eta_minutes", 15)

    packet = EmergencyPacket(
        patient_name=profile.get("full_name", "Patient"),
        age=profile.get("age"),
        symptoms=triage.get("symptoms_summary", "Not specified"),
        urgency_level=triage.get("urgency_level", 1),
        eta_minutes=eta,
        contact_number=profile.get("phone"),
        conversation_summary=triage.get("reasoning"),
        location={
            "lat": profile.get("latitude") or 0,
            "lng": profile.get("longitude") or 0,
        }
        if profile.get("latitude")
        else None,
    )

    hospital_name = selected.get("name", "the selected hospital")
    response = (
        f"✅ **Emergency notification sent to {hospital_name}**\n\n"
        f"- Estimated arrival: **{eta} minutes**\n"
        f"- Alert includes: symptoms, urgency level, and your contact info\n\n"
        f"Please proceed to the hospital. If condition worsens, call emergency services immediately."
    )

    trace = state.get("agent_trace", []) + ["emergency_coordination_agent", "notification_agent"]

    return {
        "emergency_packet": packet.model_dump(),
        "selected_hospital_id": selected_id,
        "final_response": response,
        "agent_trace": trace,
    }
