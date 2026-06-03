# API Specification
# CareHealth AI — REST API v1

**Base URL:** `https://api.carehealth.ai/v1`  
**Format:** JSON  
**Auth:** Bearer JWT  
**OpenAPI:** `backend/openapi.yaml`

---

## 1. Authentication

### POST `/auth/register`

```json
// Request
{
  "email": "patient@example.com",
  "password": "securePassword123",
  "role": "patient",
  "full_name": "Jane Doe",
  "phone": "+919876543210"
}

// Response 201
{
  "user_id": "uuid",
  "access_token": "jwt",
  "refresh_token": "jwt",
  "token_type": "bearer",
  "expires_in": 3600
}
```

### POST `/auth/login`

### POST `/auth/refresh`

### POST `/auth/logout`

---

## 2. Patient Profile

### GET `/patients/me`

### PUT `/patients/me`

```json
{
  "full_name": "Jane Doe",
  "age": 45,
  "gender": "female",
  "city": "Mumbai",
  "latitude": 19.0760,
  "longitude": 72.8777,
  "medical_history": ["hypertension"],
  "chronic_diseases": ["diabetes_type_2"],
  "allergies": ["penicillin"],
  "insurance_provider": "Star Health",
  "emergency_contacts": [
    { "name": "John Doe", "phone": "+919999999999", "relation": "spouse" }
  ]
}
```

### POST `/patients/me/consent`

```json
{
  "consent_type": "data_processing",
  "version": "1.0",
  "granted": true
}
```

---

## 3. Conversations & Triage (Core)

### POST `/conversations`

Start a new triage session.

```json
// Response 201
{
  "conversation_id": "uuid",
  "status": "active",
  "disclaimer": "This system does not diagnose..."
}
```

### POST `/conversations/{id}/messages`

Send user message; orchestrator runs multi-agent pipeline.

```json
// Request
{
  "content": "My father has severe chest pain and sweating"
}

// Response 200
{
  "message_id": "uuid",
  "role": "assistant",
  "content": "I understand this may be urgent...",
  "triage": {
    "urgency_level": 1,
    "urgency_label": "CRITICAL",
    "recommended_specialty": "Cardiology",
    "confidence_score": 0.92,
    "reasoning": "Chest pain with diaphoresis suggests possible cardiac event...",
    "follow_up_questions": [],
    "requires_emergency_flow": true
  },
  "next_actions": ["select_hospital", "call_emergency_services"],
  "agent_trace": ["triage_agent", "emergency_coordination_agent"]
}
```

### GET `/conversations/{id}`

### GET `/conversations/{id}/messages`

### GET `/conversations/{id}/triage`

Latest structured triage assessment.

---

## 4. Hospitals

### GET `/hospitals`

Query params: `city`, `specialty`, `emergency_only`, `lat`, `lng`, `radius_km`, `insurance`, `limit`

```json
// Response
{
  "hospitals": [
    {
      "id": "uuid",
      "name": "Apollo Hospital",
      "distance_km": 2.4,
      "rank_score": 0.89,
      "has_emergency_services": true,
      "has_trauma_center": true,
      "rating": 4.5,
      "eta_minutes": 12
    }
  ]
}
```

### GET `/hospitals/{id}`

### POST `/hospitals/rank`

Body: patient location, specialty, urgency_level, insurance → ranked list.

---

## 5. Doctors

### GET `/doctors`

Query: `specialty`, `hospital_id`, `city`, `available_from`, `available_to`

### GET `/doctors/{id}`

### GET `/doctors/{id}/slots`

---

## 6. Emergency

### POST `/emergency/alerts`

Patient selects hospital; creates alert + queues notifications.

```json
// Request
{
  "conversation_id": "uuid",
  "hospital_id": "uuid",
  "patient_latitude": 19.0760,
  "patient_longitude": 72.8777
}

// Response 201
{
  "alert_id": "uuid",
  "status": "sent",
  "eta_minutes": 14,
  "packet": {
    "patient_name": "Raj Kumar",
    "age": 67,
    "symptoms": "Severe chest pain, sweating",
    "urgency_level": 1,
    "eta_minutes": 14,
    "contact_number": "+919876543210"
  },
  "navigation_url": "https://maps.google.com/..."
}
```

### GET `/emergency/alerts` (hospital_staff)

### PATCH `/emergency/alerts/{id}/acknowledge`

---

## 7. Appointments

### POST `/appointments`

```json
{
  "doctor_id": "uuid",
  "slot_id": "uuid",
  "conversation_id": "uuid",
  "chief_complaint": "Knee pain for 6 months"
}
```

### GET `/appointments`

### GET `/appointments/{id}`

### PATCH `/appointments/{id}/cancel`

### PATCH `/appointments/{id}/reschedule`

```json
{ "new_slot_id": "uuid" }
```

---

## 8. Notifications

### GET `/notifications`

### PATCH `/notifications/{id}/read`

### WebSocket `/ws/hospital/{hospital_id}`

Real-time emergency dashboard events.

---

## 9. Hospital Dashboard (hospital_staff)

### GET `/hospital/dashboard/summary`

### GET `/hospital/dashboard/incoming`

### PUT `/hospital/bed-availability`

---

## 10. Doctor Dashboard

### GET `/doctor/appointments`

### GET `/doctor/schedule`

---

## 11. Admin

### POST `/admin/hospitals`

### POST `/admin/doctors`

### POST `/admin/slots/generate`

---

## 12. Error Format

```json
{
  "error": {
    "code": "TRIAGE_SAFETY_BLOCKED",
    "message": "Request cannot be fulfilled: diagnostic language detected",
    "request_id": "req_uuid"
  }
}
```

| HTTP | Code | Meaning |
|------|------|---------|
| 400 | VALIDATION_ERROR | Invalid input |
| 401 | UNAUTHORIZED | Missing/invalid JWT |
| 403 | FORBIDDEN | RBAC violation |
| 404 | NOT_FOUND | Resource missing |
| 409 | SLOT_UNAVAILABLE | Booking conflict |
| 429 | RATE_LIMITED | Too many requests |
| 500 | INTERNAL_ERROR | Server error |

---

## 13. Rate Limits

| Endpoint | Limit |
|----------|-------|
| `/conversations/*/messages` | 30/min per user |
| `/emergency/alerts` | 5/hour per user |
| `/auth/login` | 10/min per IP |

---

## 14. Webhooks (Hospital Integration)

### POST `https://hospital-system.example/webhooks/carehealth`

```json
{
  "event": "emergency.patient_incoming",
  "alert_id": "uuid",
  "packet": { ... },
  "timestamp": "2026-06-03T10:00:00Z",
  "signature": "hmac_sha256"
}
```
