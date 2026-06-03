"""Doctor Discovery Agent."""

from datetime import UTC, datetime, timedelta

from app.agents.state import AgentState

SAMPLE_DOCTORS = [
    {
        "id": "d1",
        "name": "Dr. Ananya Sharma",
        "specialty": "Orthopedics",
        "hospital": "Apollo Multispecialty Hospital",
        "experience_years": 15,
        "consultation_fee": 1500,
        "rating": 4.8,
        "languages": ["English", "Hindi"],
    },
    {
        "id": "d2",
        "name": "Dr. Rajesh Mehta",
        "specialty": "Orthopedics",
        "hospital": "Fortis Memorial Hospital",
        "experience_years": 20,
        "consultation_fee": 2000,
        "rating": 4.6,
        "languages": ["English", "Marathi"],
    },
]


async def doctor_discovery_agent_node(state: AgentState) -> dict:
    triage = state.get("triage_result") or {}
    specialty = triage.get("recommended_specialty") or "General Medicine"

    doctors = [d for d in SAMPLE_DOCTORS if d["specialty"].lower() == specialty.lower()]
    if not doctors:
        doctors = SAMPLE_DOCTORS

    base = datetime.now(UTC)
    for doc in doctors:
        doc["slots"] = [
            {
                "slot_id": f"{doc['id']}-s{i}",
                "start_time": (base + timedelta(days=i, hours=10)).isoformat(),
                "available": True,
            }
            for i in range(1, 4)
        ]

    lines = [f"Recommended **{specialty}** specialists:", ""]
    for doc in doctors:
        next_slot = doc["slots"][0]["start_time"][:10]
        lines.append(
            f"- **{doc['name']}** @ {doc['hospital']} — "
            f"₹{doc['consultation_fee']}, ★{doc['rating']}, next slot: {next_slot}"
        )

    trace = state.get("agent_trace", []) + ["doctor_discovery_agent"]

    return {
        "doctors": doctors,
        "final_response": "\n".join(lines),
        "agent_trace": trace,
    }
