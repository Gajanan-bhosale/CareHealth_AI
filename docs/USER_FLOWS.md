# User Flows
# CareHealth AI

---

## 1. Patient Onboarding

```
Landing → Sign Up → Email Verify → Consent Screen → Profile Setup → Dashboard
```

**Consent screen (required):**
- Data processing for navigation purposes
- Not a substitute for medical care
- Emergency: call local emergency number

---

## 2. Emergency Flow (Level 1)

```mermaid
flowchart TD
    A[Open Chat] --> B[Describe Symptoms]
    B --> C{AI Triage}
    C -->|Level 1| D[Red Emergency Banner]
    D --> E[Show Disclaimer + Call 911/112 CTA]
    E --> F[Minimal Follow-ups]
    F --> G[Ranked Emergency Hospitals Map/List]
    G --> H{Select Hospital}
    H --> I[Confirm Contact Number]
    I --> J[Send Alert + Show ETA]
    J --> K[Turn-by-turn Navigation Link]
    K --> L[Track Alert Status]
```

**UI States:**
- `EMERGENCY_DETECTED` — full-width red alert
- `HOSPITAL_SELECTION` — map + list hybrid
- `ALERT_SENT` — confirmation with alert ID
- `IN_TRANSIT` — live ETA updates (optional v2)

---

## 3. Urgent Flow (Level 2)

```
Symptoms → Triage → Same-day recommendation
    → Nearby hospitals / urgent care
    → Doctor slots today or tomorrow AM
    → Book or "Walk-in advised" message
```

---

## 4. Routine Flow (Level 3)

```
Symptoms → Triage → Specialty identified
    → Doctor list (filters: language, fee, rating)
    → Hospital affiliation shown
    → Calendar slot picker
    → Confirm booking
    → Email/SMS confirmation
```

**Example: Knee pain 6 months**
- Specialty: Orthopedics
- Follow-up: swelling? injury? mobility impact?
- Show 3–10 doctors with next available slot

---

## 5. Ambiguous Symptom Flow

```
"I feel pressure in my chest"
    → Agent: "I want to ask a few questions to guide you safely."
    → Q1: Age?
    → Q2: History of heart disease?
    → Q3: Shortness of breath?
    → Q4: Duration?
    → Re-triage with enriched context
    → Explain reasoning in plain language
```

---

## 6. Hospital Staff Flow

```
Login (hospital_staff role)
    → Dashboard: Active Emergency Alerts (priority sort)
    → Alert detail: patient packet, ETA, map
    → Acknowledge → Status: acknowledged
    → Mark patient arrived
    → Update bed availability (optional)
```

---

## 7. Doctor Flow

```
Login (doctor role)
    → Today's appointments
    → Patient chief complaint (from triage, no diagnosis)
    → Mark complete / no-show
    → Manage availability slots (admin-approved)
```

---

## 8. Conversation Resume

```
Patient returns → "Continue previous conversation?"
    → Load Redis context + last 20 messages
    → Supervisor reads last triage state
    → Continue from appropriate agent
```

---

## 9. Error & Edge Cases

| Scenario | UX |
|----------|-----|
| User asks for diagnosis | Polite refusal + navigation focus |
| User asks for medicine | Refusal + "speak with a pharmacist/doctor" |
| No hospitals in radius | Expand radius + telehealth suggestion (v2) |
| Booking conflict | Show next 3 slots |
| Network error | Retry + offline message |

---

## 10. Accessibility

- WCAG 2.1 AA contrast on emergency banners
- Screen reader announces urgency level
- Large tap targets on hospital selection (mobile-first)
- Voice input for symptoms (v2)
