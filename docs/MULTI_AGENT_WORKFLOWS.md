# Multi-Agent Workflows
# CareHealth AI — LangGraph

---

## 1. Agent Registry

| Agent | Model | Tools | Output |
|-------|-------|-------|--------|
| **Supervisor** | GPT-4o-mini | `route_to_agent` | Next agent name |
| **Triage Agent** | GPT-4o | `get_profile`, `save_triage`, `check_red_flags` | `TriageOutput` |
| **Hospital Discovery** | GPT-4o-mini | `search_hospitals`, `rank_hospitals`, `get_eta` | Ranked hospital list |
| **Doctor Discovery** | GPT-4o-mini | `search_doctors`, `get_slots` | Doctors + availability |
| **Booking Agent** | GPT-4o-mini | `reserve_slot`, `create_appointment` | Booking confirmation |
| **Emergency Coordination** | GPT-4o-mini | `build_packet`, `create_alert`, `get_navigation` | Emergency packet |
| **Notification Agent** | Rule-based + LLM templates | `enqueue_notification` | Delivery receipts |

---

## 2. Supervisor Routing Logic

```python
def supervisor_route(state: AgentState) -> str:
    if not state.get("triage_result"):
        return "triage_agent"

    urgency = state["triage_result"]["urgency_level"]
    follow_ups = state["triage_result"].get("follow_up_questions", [])

    if follow_ups and state.get("awaiting_follow_up"):
        return "triage_agent"

    if urgency == 1:
        if not state.get("hospitals"):
            return "hospital_discovery_agent"
        if state.get("selected_hospital_id") and not state.get("emergency_packet"):
            return "emergency_coordination_agent"
        return "END"

    if urgency == 2:
        if not state.get("hospitals"):
            return "hospital_discovery_agent"
        return "doctor_discovery_agent"

    # Level 3
    if state.get("booking_request"):
        return "booking_agent"
    if not state.get("doctors"):
        return "doctor_discovery_agent"
    return "END"
```

---

## 3. Triage Agent Prompt Principles

**System instructions (summary):**
- You are a healthcare **navigation** assistant, NOT a diagnostician.
- Never state the patient "has" a disease.
- Never recommend medications or dosages.
- Classify urgency 1–3 with transparent reasoning.
- Ask minimal follow-ups for emergencies; more for ambiguous cases.
- Always include confidence score 0–1.

**Tool: `check_red_flags`**
Keyword + semantic match for: chest pain, facial droop, arm weakness, speech difficulty, severe bleeding, unconscious, choking, anaphylaxis.

---

## 4. Hospital Discovery Agent

**Inputs:** `urgency_level`, `recommended_specialty`, `patient lat/lng`, `insurance`

**Process:**
1. `search_hospitals(city, emergency_only=urgency==1)`
2. `rank_hospitals()` using Smart Ranking Engine
3. `get_eta()` for top 5 via Google Maps Distance Matrix
4. Format patient-friendly explanations

---

## 5. Emergency Coordination Agent

**Triggers:** `selected_hospital_id` + `urgency_level == 1`

**Steps:**
1. Aggregate symptoms from conversation + triage
2. Build `EmergencyPacket` schema
3. `create_alert()` → PostgreSQL + RabbitMQ
4. `get_navigation()` → Maps deep link
5. Return: "Hospital has been notified. ETA: X minutes."

---

## 6. Booking Agent

**Concurrency:**
- Redis lock `slot:lock:{slot_id}` (5 min TTL)
- DB transaction: `UPDATE slots SET status='booked' WHERE id=? AND status='available'`

**On failure:** Suggest next available slots.

---

## 7. Notification Agent

| Trigger | Channels |
|---------|----------|
| Emergency alert | SMS (patient confirm), Email, Hospital dashboard, optional Push |
| Appointment booked | Email + SMS to patient |
| Reminder 24h/1h | SMS + Push |

**Message templates:** Stored in `backend/app/templates/notifications/`

---

## 8. Inter-Agent Message Protocol

Agents do not call each other directly. **Supervisor** mutates shared `AgentState`:

```json
{
  "conversation_id": "uuid",
  "triage_result": { "urgency_level": 1, ... },
  "hospitals": [{ "id": "...", "rank_score": 0.89 }],
  "selected_hospital_id": null,
  "final_response": null
}
```

Each agent returns:
```json
{
  "state_updates": { ... },
  "messages": [{ "role": "assistant", "content": "..." }],
  "next_agent": "hospital_discovery_agent" | "END"
}
```

---

## 9. Failure Handling

| Failure | Behavior |
|---------|----------|
| OpenAI timeout | Retry 2x, then rule-based urgency from keywords |
| Maps API down | Show hospitals without ETA; disclaimer |
| RabbitMQ down | Sync fallback write + alert ops |
| Safety block | Static safe message + urge emergency services |

---

## 10. Example Trace (Chest Pain)

```
1. Supervisor → triage_agent
2. triage_agent: Level 1, confidence 0.94, follow_ups: []
3. Supervisor → hospital_discovery_agent
4. hospital_discovery: 5 hospitals ranked
5. [USER selects hospital]
6. Supervisor → emergency_coordination_agent
7. emergency_coordination: packet created, alert_id=...
8. Supervisor → notification_agent
9. notification_agent: 4 messages enqueued
10. END
```
