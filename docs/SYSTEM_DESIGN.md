# System Design Document
# CareHealth AI

**Version:** 1.0.0

---

## 1. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              CLIENT LAYER                                    │
│  Next.js (Patient / Doctor / Hospital Dashboards) + WebSocket Client        │
└───────────────────────────────────┬─────────────────────────────────────────┘
                                    │ HTTPS / WSS
┌───────────────────────────────────▼─────────────────────────────────────────┐
│                           API GATEWAY (AWS ALB / NGINX)                        │
│                    Rate Limiting │ TLS │ WAF │ JWT Validation                  │
└───────────────────────────────────┬─────────────────────────────────────────┘
                                    │
        ┌───────────────────────────┼───────────────────────────┐
        ▼                           ▼                           ▼
┌───────────────┐         ┌─────────────────┐         ┌─────────────────┐
│  FastAPI      │         │  WebSocket      │         │  Admin API      │
│  REST Service │         │  Service        │         │  Service        │
└───────┬───────┘         └────────┬────────┘         └────────┬────────┘
        │                          │                           │
        └──────────────────────────┼───────────────────────────┘
                                   │
┌──────────────────────────────────▼──────────────────────────────────────────┐
│                        ORCHESTRATION LAYER (LangGraph)                       │
│  Supervisor → Triage │ Hospital │ Doctor │ Booking │ Emergency │ Notify    │
└──────────────────────────────────┬──────────────────────────────────────────┘
                                   │
        ┌──────────────────────────┼──────────────────────────┐
        ▼                          ▼                          ▼
┌───────────────┐         ┌─────────────────┐         ┌─────────────────┐
│ PostgreSQL    │         │ Redis           │         │ RabbitMQ        │
│ Primary DB    │         │ Cache / Session │         │ Event Bus       │
└───────────────┘         └─────────────────┘         └────────┬────────┘
                                                                 │
                    ┌────────────────────────────────────────────┤
                    ▼                    ▼                         ▼
            ┌──────────────┐    ┌──────────────┐          ┌──────────────┐
            │ Notification │    │ Audit Worker │          │ Reminder     │
            │ Workers      │    │              │          │ Scheduler    │
            └──────┬───────┘    └──────────────┘          └──────────────┘
                   │
     ┌─────────────┼─────────────┐
     ▼             ▼             ▼
 Twilio SMS   SendGrid/SES   FCM Push
```

---

## 2. Low-Level Architecture

### 2.1 Request Path — Chat Message

1. Client `POST /conversations/{id}/messages`
2. API validates JWT + RBAC (patient owns conversation)
3. Persist user message to `messages`
4. Load conversation context from Redis (fallback PostgreSQL)
5. Invoke **LangGraph Supervisor** with state:
   - `messages`, `patient_profile`, `last_triage`, `urgency_level`
6. Supervisor routes to **Triage Agent** (always first on new symptom)
7. Triage Agent calls tools: `get_patient_profile`, `save_triage_assessment`
8. If Level 1 → **Emergency Coordination Agent** + **Hospital Discovery**
9. If Level 2/3 → **Doctor Discovery** + optional **Booking Agent**
10. **Notification Agent** enqueued via RabbitMQ for side effects
11. Persist assistant message + structured triage
12. Return response + `next_actions`

### 2.2 Event-Driven Components

| Event | Publisher | Consumers |
|-------|-----------|-----------|
| `triage.completed` | Orchestrator | Analytics, Audit |
| `emergency.alert.created` | Emergency API | SMS Worker, Email Worker, WS Broadcast |
| `appointment.booked` | Booking Agent | Reminder Scheduler, Notification |
| `appointment.cancelled` | Booking API | Notification, Slot Release |

### 2.3 Queue Design (RabbitMQ)

**Exchanges:**
- `carehealth.events` (topic)

**Queues:**
| Queue | Routing Key | Purpose |
|-------|-------------|---------|
| `notifications.sms` | `notify.sms.*` | Twilio delivery |
| `notifications.email` | `notify.email.*` | Email delivery |
| `notifications.push` | `notify.push.*` | FCM |
| `notifications.dashboard` | `notify.dashboard.*` | Hospital WS fanout |
| `audit.write` | `audit.*` | Async audit persistence |
| `appointments.reminders` | `appointment.reminder` | Cron-triggered |

**DLQ:** `*.dlq` with 3 retries, exponential backoff.

---

## 3. Multi-Agent Communication Flow

```
                    ┌─────────────────┐
                    │   Supervisor    │
                    │   (LangGraph)   │
                    └────────┬────────┘
                             │
         ┌───────────────────┼───────────────────┐
         ▼                   ▼                   ▼
  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
  │   Triage    │    │  Hospital   │    │   Doctor    │
  │   Agent     │───▶│  Discovery  │    │  Discovery  │
  └──────┬──────┘    └──────┬──────┘    └──────┬──────┘
         │                  │                  │
         │ Level 1          │                  │
         ▼                  ▼                  ▼
  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
  │ Emergency   │◀───│  Ranked     │    │  Booking    │
  │ Coordination│    │  Hospitals  │    │  Agent      │
  └──────┬──────┘    └─────────────┘    └──────┬──────┘
         │                                      │
         └──────────────────┬───────────────────┘
                            ▼
                    ┌─────────────┐
                    │ Notification│
                    │   Agent     │
                    └─────────────┘
```

**Shared State (LangGraph):**

```python
class AgentState(TypedDict):
    conversation_id: str
    patient_id: str
    messages: list[dict]
    patient_profile: dict
    triage_result: dict | None
    urgency_level: int | None
    recommended_specialty: str | None
    hospitals: list[dict]
    doctors: list[dict]
    selected_hospital_id: str | None
    emergency_packet: dict | None
    booking_request: dict | None
    next_agent: str | None
    final_response: str | None
```

---

## 4. Smart Hospital Ranking Engine

```python
def rank_hospital(hospital, context):
    specialty_match = 1.0 if context.specialty in hospital.departments else 0.3
    distance_score = max(0, 1 - (hospital.distance_km / context.max_radius_km))
    availability = min(1.0, hospital.bed_availability / 10) if context.urgency <= 2 else 0.5
    rating_score = hospital.rating / 5.0
    insurance_match = 1.0 if context.insurance in hospital.insurance_accepted else 0.0
    emergency_bonus = 0.15 if context.urgency_level == 1 and hospital.has_emergency_services else 0

    score = (
        0.30 * specialty_match
        + 0.25 * distance_score
        + 0.20 * availability
        + 0.15 * rating_score
        + 0.10 * insurance_match
        + emergency_bonus
    )
    return score
```

---

## 5. AI Triage Engine Design

### 5.1 Pipeline

1. **Input sanitization** — PII handling, injection guard
2. **Rule-based pre-screen** — keyword red flags (chest pain, stroke FAST, etc.)
3. **LLM structured extraction** — GPT with `TriageOutput` schema
4. **Safety validator** — block diagnosis/prescription phrasing
5. **Confidence calibration** — if confidence < 0.7, force follow-up questions
6. **Persist** — `triage_assessments` + audit

### 5.2 Structured Output Schema

```json
{
  "urgency_level": 1,
  "urgency_label": "CRITICAL",
  "recommended_specialty": "Cardiology",
  "symptoms_summary": "Severe chest pain with sweating",
  "reasoning": "Non-exhaustive clinical navigation rationale...",
  "confidence_score": 0.91,
  "follow_up_questions": [],
  "red_flags": ["chest_pain", "diaphoresis"],
  "requires_emergency_flow": true,
  "disclaimer_acknowledged": true
}
```

### 5.3 Safety Checks

- Regex + LLM judge for diagnostic claims ("you have", "diagnosed with")
- Prescription block ("take", "mg", drug names in recommendation context)
- Escalation message: "If you believe this is life-threatening, call local emergency services now."

---

## 6. Notification Architecture

```
Emergency Alert Created
        │
        ▼
  RabbitMQ (fanout)
        │
   ┌────┴────┬────────┬──────────┐
   ▼         ▼        ▼          ▼
 SMS      Email    Push      Dashboard WS
Worker    Worker   Worker     Gateway
```

**Idempotency:** `notification_id` + `channel` unique constraint.

---

## 7. Scalability Strategy

| Layer | Strategy |
|-------|----------|
| API | Horizontal pods (K8s HPA on CPU/latency) |
| WebSocket | Sticky sessions + Redis pub/sub for cross-pod broadcast |
| PostgreSQL | Read replicas for hospital/doctor search |
| Redis | Cluster mode for session + cache |
| RabbitMQ | Quorum queues, mirrored in prod |
| LLM | Request queue + concurrency limits per tenant |

**Target:** 10K concurrent conversations → ~500 API pods (with caching), LLM rate limit via token bucket.

---

## 8. Security Architecture

- **Auth:** JWT (access 1h, refresh 7d), bcrypt passwords
- **RBAC:** `patient`, `doctor`, `hospital_staff`, `admin`
- **Encryption:** TLS 1.3 in transit; AES-256 at rest (RDS, S3)
- **Secrets:** AWS Secrets Manager
- **API:** Input validation (Pydantic), OWASP headers, CORS allowlist
- **Audit:** All PHI access logged to `audit_logs`

---

## 9. Compliance Design

| Requirement | Implementation |
|-------------|----------------|
| Consent | `consent_records` before triage |
| Minimum necessary | Agents fetch only required profile fields |
| Right to access | Export API for patient data |
| Retention | Configurable TTL jobs |
| Audit trails | Immutable `audit_logs` |
| BAA-ready | AWS HIPAA-eligible services when enabled |

---

## 10. Deployment Topology (AWS)

```
Route 53 → CloudFront → ALB
              │
    ┌─────────┴─────────┐
    ▼                   ▼
 EKS Cluster         RDS PostgreSQL
 (API, Workers,      ElastiCache Redis
  WS Gateway)         Amazon MQ (RabbitMQ)
```

**Environments:** dev, staging, prod (separate VPCs, no cross-env PHI).

---

## 11. Observability

- **Logs:** JSON structured → CloudWatch / ELK
- **Metrics:** Prometheus (request latency, triage level distribution, alert delivery)
- **Traces:** OpenTelemetry → Jaeger
- **Alerts:** PagerDuty on emergency notification failure rate > 1%

---

See also: [ARCHITECTURE.md](./ARCHITECTURE.md), [MULTI_AGENT_WORKFLOWS.md](./MULTI_AGENT_WORKFLOWS.md)
