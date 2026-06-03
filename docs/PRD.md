# Product Requirements Document (PRD)
# AI Healthcare Navigation & Triage Agent

**Version:** 1.0.0  
**Status:** Production Blueprint  
**Last Updated:** June 3, 2026  
**Product Codename:** CareHealth AI

---

## 1. Executive Summary

CareHealth AI is an intelligent healthcare navigation and triage platform that serves as the **first point of contact** for patients seeking medical care. The system analyzes symptoms in natural language, classifies urgency, routes patients to appropriate care pathways, and coordinates with hospitals and doctors—**without diagnosing diseases or prescribing medications**.

### 1.1 Problem Statement

- Patients lack clarity on urgency and appropriate specialty.
- Emergency cases are delayed due to poor initial routing.
- Appointment booking is fragmented across providers.
- Hospitals receive incomplete pre-arrival information in emergencies.

### 1.2 Solution

An AI-powered multi-agent system that:
- Converses naturally with patients
- Classifies triage urgency (Level 1–3)
- Recommends specialty, hospitals, and doctors
- Coordinates emergency notifications with ETA
- Books non-emergency appointments

### 1.3 Success Metrics (KPIs)

| Metric | Target (Year 1) |
|--------|-----------------|
| Time to first recommendation | < 90 seconds |
| Emergency detection accuracy | > 95% sensitivity |
| False emergency rate | < 5% |
| Appointment booking completion | > 70% |
| Patient satisfaction (CSAT) | > 4.2/5 |
| Hospital alert delivery (p95) | < 10 seconds |

---

## 2. Scope & Boundaries

### 2.1 In Scope

- Symptom intake via conversational AI
- Urgency classification (3 levels)
- Specialty recommendation
- Hospital/doctor discovery and ranking
- Emergency workflow with hospital notification
- Appointment booking, reschedule, cancel
- Patient, doctor, and hospital dashboards
- Notifications (push, SMS, email, dashboard)
- Patient profile and conversation memory
- Audit logs and consent management

### 2.2 Explicitly Out of Scope (v1)

- Disease diagnosis
- Medication prescription
- Lab result interpretation as clinical diagnosis
- Replacing physician judgment
- Insurance claims adjudication
- Telemedicine video (v2 roadmap)

### 2.3 Regulatory Positioning

The product is positioned as a **healthcare navigation and triage assistant**, not a medical device for diagnosis. All user-facing surfaces display mandatory disclaimers. Clinical decisions remain with licensed providers.

---

## 3. User Personas

| Persona | Goals | Pain Points |
|---------|-------|-------------|
| **Patient (Self)** | Know urgency, find care fast | Confusion, fear, wrong ER visits |
| **Caregiver** | Help family member in crisis | Stress, lack of hospital info |
| **Hospital Triage Staff** | Prepare for incoming emergency | Incomplete patient data |
| **Doctor** | Manage schedule, see context | No-shows, poor prep |
| **Hospital Admin** | Bed capacity, alerts | Alert fatigue, bad data |

---

## 4. User Journeys

### 4.1 Emergency Flow

```
Patient: "My father has severe chest pain and sweating."
    → Triage Agent detects Level 1 CRITICAL
    → Follow-up: age, consciousness, breathing (minimal, fast)
    → Emergency Coordination Agent activates
    → Hospital Discovery ranks emergency-capable facilities
    → Patient selects hospital
    → Emergency packet generated + notifications sent
    → ETA calculated (Google Maps)
    → Navigation assistance provided
```

### 4.2 Non-Emergency Flow

```
Patient: "I have knee pain for 6 months."
    → Triage Agent: Level 3 ROUTINE, specialty = Orthopedics
    → Optional follow-ups: swelling, injury history
    → Doctor Discovery + Hospital Discovery
    → Booking Agent shows slots
    → Patient books appointment
    → Confirmation + reminders sent
```

### 4.3 Incomplete Information Flow

```
Patient: "I feel pressure in my chest."
    → Agent asks: age, heart history, breathing difficulty, duration
    → Re-evaluates urgency with structured context
    → Explains reasoning transparently
```

---

## 5. Functional Requirements

### 5.1 AI Triage Engine

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-T01 | Classify urgency into Level 1, 2, or 3 | P0 |
| FR-T02 | Map symptoms to medical specialty | P0 |
| FR-T03 | Multi-step reasoning with confidence score | P0 |
| FR-T04 | Follow-up question generation when data insufficient | P0 |
| FR-T05 | Safety checks block diagnostic/prescription language | P0 |
| FR-T06 | Structured JSON output for downstream agents | P0 |
| FR-T07 | Medical disclaimer on every triage session | P0 |

**Urgency Definitions:**

| Level | Name | Examples | System Action |
|-------|------|----------|---------------|
| 1 | CRITICAL | Chest pain, stroke signs, severe SOB, major trauma, heavy bleeding, LOC | Emergency routing immediately |
| 2 | URGENT | Severe abdominal pain, high fever, serious infection | Same-day consultation |
| 3 | ROUTINE | Skin issues, chronic knee pain, follow-ups | Appointment booking |

### 5.2 Patient Profile

| Field | Required | Notes |
|-------|----------|-------|
| Name | Yes | |
| Age | Yes for triage | |
| Gender | Optional | |
| City / Location | Yes for routing | Geo for distance |
| Medical history | Optional | Improves triage |
| Chronic diseases | Optional | |
| Allergies | Optional | |
| Insurance | Optional | Ranking factor |
| Emergency contacts | Recommended | Emergency flow |

### 5.3 Hospital & Doctor Discovery

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-H01 | Rank hospitals by specialty, distance, emergency capability | P0 |
| FR-H02 | Filter by insurance acceptance | P1 |
| FR-H03 | Show ICU, trauma, department flags | P0 |
| FR-D01 | Rank doctors by specialty, ratings, availability | P0 |
| FR-D02 | Display fees, languages, qualifications | P1 |

**Ranking Algorithm (weighted):**

```
score = 0.30 × specialty_match
      + 0.25 × distance_score
      + 0.20 × availability_score
      + 0.15 × rating_score
      + 0.10 × insurance_match
      + emergency_bonus (if Level 1 and hospital has ER/trauma)
```

### 5.4 Emergency Alert System

When patient confirms hospital:

```json
{
  "patient_name": "string",
  "age": 0,
  "symptoms": "string",
  "urgency_level": 1,
  "eta_minutes": 0,
  "contact_number": "string",
  "conversation_summary": "string",
  "location": { "lat": 0, "lng": 0 }
}
```

Channels: Push, SMS (Twilio), Email, Hospital WebSocket/dashboard.

### 5.5 Booking Engine

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-B01 | View available slots | P0 |
| FR-B02 | Book appointment | P0 |
| FR-B03 | Cancel / reschedule | P0 |
| FR-B04 | Reminders (24h, 1h) | P1 |
| FR-B05 | Prevent double-booking | P0 |

### 5.6 Dashboards

**Patient:** symptoms history, appointments, reports, notifications  
**Doctor:** appointments, patient list, schedule  
**Hospital:** incoming patients, emergency alerts, bed/doctor availability

---

## 6. Non-Functional Requirements

| Category | Requirement |
|----------|-------------|
| Availability | 99.9% API uptime |
| Latency | Triage response p95 < 3s (excl. LLM cold start) |
| Scalability | 10K concurrent chat sessions (horizontal) |
| Security | JWT, RBAC, encryption at rest/transit |
| Compliance | HIPAA-aware design, consent, audit trails |
| Observability | Structured logs, traces, metrics |

---

## 7. Multi-Agent Architecture (Product View)

| Agent | Responsibility |
|-------|----------------|
| **Triage Agent** | Symptom analysis, urgency, specialty, follow-ups |
| **Hospital Discovery Agent** | Search, rank, filter hospitals |
| **Doctor Discovery Agent** | Search, rank doctors and slots |
| **Booking Agent** | Schedule, cancel, reschedule |
| **Emergency Coordination Agent** | Packet, ETA, hospital handoff |
| **Notification Agent** | SMS, email, push, dashboard events |

**Orchestration:** LangGraph supervisor routes by urgency and conversation state.

---

## 8. Assumptions & Dependencies

- OpenAI API availability and rate limits managed
- Google Maps API for distance/ETA
- Twilio for SMS
- Hospital/doctor data seeded or integrated via admin API
- Licensed medical disclaimer reviewed by legal (before launch)

---

## 9. Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| False negative on emergency | Critical | High-sensitivity prompts, keyword rules, human escalation path |
| Hallucinated hospital data | High | Tool-only data from DB, no free-form facility invention |
| Privacy breach | Critical | Encryption, RBAC, audit logs, minimum necessary data |
| Alert fatigue at hospitals | Medium | Severity-based routing, deduplication |

---

## 10. Release Phases

| Phase | Scope | Timeline |
|-------|-------|----------|
| MVP | Triage chat, L1–L3 routing, hospital list, mock booking | 8 weeks |
| Beta | Real booking, emergency notifications, dashboards | +6 weeks |
| GA | Insurance ranking, multi-language, K8s prod, compliance audit | +8 weeks |

See [ROADMAP.md](./ROADMAP.md) for engineering breakdown.

---

## 11. Acceptance Criteria (MVP)

- [ ] User can complete triage conversation with follow-ups
- [ ] Level 1 case triggers emergency UI and hospital selection
- [ ] Emergency packet sent to hospital channel within 10s p95
- [ ] Level 3 case shows orthopedic doctors and bookable slots
- [ ] Disclaimers visible on chat and triage results
- [ ] JWT auth with patient/hospital/doctor roles
- [ ] All triage decisions logged with audit trail

---

**Document Owners:** Product, Clinical Advisory (consultant), Engineering Lead
