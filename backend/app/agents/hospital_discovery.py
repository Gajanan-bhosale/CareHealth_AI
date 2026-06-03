"""Hospital Discovery Agent."""

from app.agents.state import AgentState
from app.services.ranking import HospitalCandidate, RankingContext, rank_hospitals


# Seed data used when DB not connected — production uses DB tool
SAMPLE_HOSPITALS = [
    HospitalCandidate(
        id="h1",
        name="Apollo Multispecialty Hospital",
        distance_km=2.4,
        rating=4.6,
        bed_availability=12,
        insurance_accepted=["Star Health", "ICICI Lombard"],
        has_emergency_services=True,
        departments=["Cardiology", "Neurology", "Orthopedics", "Emergency Medicine"],
    ),
    HospitalCandidate(
        id="h2",
        name="Fortis Memorial Hospital",
        distance_km=5.1,
        rating=4.4,
        bed_availability=8,
        insurance_accepted=["Star Health"],
        has_emergency_services=True,
        departments=["Cardiology", "Trauma", "Emergency Medicine"],
    ),
    HospitalCandidate(
        id="h3",
        name="Lilavati Hospital",
        distance_km=7.8,
        rating=4.7,
        bed_availability=5,
        insurance_accepted=["ICICI Lombard"],
        has_emergency_services=True,
        departments=["Cardiology", "Neurology", "Orthopedics"],
    ),
]


async def hospital_discovery_agent_node(state: AgentState) -> dict:
    triage = state.get("triage_result") or {}
    specialty = triage.get("recommended_specialty") or "Emergency Medicine"
    urgency = triage.get("urgency_level") or 3
    profile = state.get("patient_profile") or {}

    context = RankingContext(
        specialty=specialty,
        urgency_level=urgency,
        insurance=profile.get("insurance_provider"),
        patient_lat=profile.get("latitude"),
        patient_lng=profile.get("longitude"),
    )

    candidates = SAMPLE_HOSPITALS
    if urgency == 1:
        candidates = [h for h in candidates if h.has_emergency_services]

    ranked = rank_hospitals(candidates, context)
    hospitals = [
        {
            "id": h.id,
            "name": h.name,
            "distance_km": h.distance_km,
            "rank_score": round(score, 3),
            "has_emergency_services": h.has_emergency_services,
            "rating": h.rating,
            "eta_minutes": int(h.distance_km * 3 + 5),
        }
        for h, score in ranked[:5]
    ]

    intro = (
        "Here are the nearest emergency-capable hospitals, ranked by specialty fit, distance, and availability:"
        if urgency == 1
        else "Here are recommended hospitals for your situation:"
    )

    lines = [intro, ""]
    for i, hosp in enumerate(hospitals, 1):
        lines.append(
            f"{i}. **{hosp['name']}** — {hosp['distance_km']} km, "
            f"ETA ~{hosp['eta_minutes']} min, rating {hosp['rating']}/5"
        )

    trace = state.get("agent_trace", []) + ["hospital_discovery_agent"]

    return {
        "hospitals": hospitals,
        "final_response": "\n".join(lines),
        "agent_trace": trace,
    }
