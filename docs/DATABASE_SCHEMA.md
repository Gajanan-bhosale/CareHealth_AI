# Database Schema
# CareHealth AI — PostgreSQL

**Version:** 1.0.0  
**Engine:** PostgreSQL 16+  
**Extensions:** `uuid-ossp`, `pgcrypto`, `postgis` (optional for geo)

---

## 1. Entity Relationship Overview

```
users ──┬── patient_profiles
        ├── hospital_staff ── hospitals
        └── doctor_profiles ── doctors

conversations ── messages ── triage_assessments
              └── agent_runs

hospitals ── hospital_departments
         └── emergency_alerts

doctors ── appointment_slots ── appointments

notifications ── notification_deliveries
audit_logs
consent_records
```

---

## 2. Core Tables

### 2.1 `users`

```sql
CREATE TYPE user_role AS ENUM ('patient', 'doctor', 'hospital_staff', 'admin');

CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email           VARCHAR(255) UNIQUE NOT NULL,
    phone           VARCHAR(20),
    password_hash   VARCHAR(255) NOT NULL,
    role            user_role NOT NULL,
    is_active       BOOLEAN DEFAULT TRUE,
    email_verified  BOOLEAN DEFAULT FALSE,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
```

### 2.2 `patient_profiles`

```sql
CREATE TABLE patient_profiles (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id             UUID UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    full_name           VARCHAR(255) NOT NULL,
    age                 SMALLINT,
    gender              VARCHAR(20),
    city                VARCHAR(100),
    latitude            DECIMAL(10, 8),
    longitude           DECIMAL(11, 8),
    medical_history     JSONB DEFAULT '[]',
    chronic_diseases    JSONB DEFAULT '[]',
    allergies           JSONB DEFAULT '[]',
    insurance_provider  VARCHAR(100),
    insurance_policy_id VARCHAR(100),
    emergency_contacts  JSONB DEFAULT '[]',
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_patient_profiles_user ON patient_profiles(user_id);
CREATE INDEX idx_patient_profiles_city ON patient_profiles(city);
```

### 2.3 `hospitals`

```sql
CREATE TABLE hospitals (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name                    VARCHAR(255) NOT NULL,
    address                 TEXT NOT NULL,
    city                    VARCHAR(100) NOT NULL,
    state                   VARCHAR(100),
    postal_code             VARCHAR(20),
    latitude                DECIMAL(10, 8) NOT NULL,
    longitude               DECIMAL(11, 8) NOT NULL,
    phone                   VARCHAR(20) NOT NULL,
    email                   VARCHAR(255),
    has_emergency_services  BOOLEAN DEFAULT FALSE,
    has_icu                 BOOLEAN DEFAULT FALSE,
    has_trauma_center       BOOLEAN DEFAULT FALSE,
    has_cardiology          BOOLEAN DEFAULT FALSE,
    has_neurology           BOOLEAN DEFAULT FALSE,
    has_orthopedics         BOOLEAN DEFAULT FALSE,
    rating                  DECIMAL(3, 2) DEFAULT 0,
    insurance_accepted      JSONB DEFAULT '[]',
    bed_availability        INTEGER DEFAULT 0,
    is_active               BOOLEAN DEFAULT TRUE,
    created_at              TIMESTAMPTZ DEFAULT NOW(),
    updated_at              TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_hospitals_city ON hospitals(city);
CREATE INDEX idx_hospitals_emergency ON hospitals(has_emergency_services) WHERE has_emergency_services = TRUE;
CREATE INDEX idx_hospitals_geo ON hospitals(latitude, longitude);
```

### 2.4 `doctors`

```sql
CREATE TABLE doctors (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id             UUID REFERENCES users(id),
    hospital_id         UUID NOT NULL REFERENCES hospitals(id),
    full_name           VARCHAR(255) NOT NULL,
    specialty           VARCHAR(100) NOT NULL,
    qualification       VARCHAR(255),
    experience_years    SMALLINT DEFAULT 0,
    consultation_fee    DECIMAL(10, 2),
    rating              DECIMAL(3, 2) DEFAULT 0,
    languages_spoken    JSONB DEFAULT '["English"]',
    bio                 TEXT,
    is_active           BOOLEAN DEFAULT TRUE,
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_doctors_specialty ON doctors(specialty);
CREATE INDEX idx_doctors_hospital ON doctors(hospital_id);
```

### 2.5 `appointment_slots`

```sql
CREATE TYPE slot_status AS ENUM ('available', 'booked', 'blocked');

CREATE TABLE appointment_slots (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    doctor_id       UUID NOT NULL REFERENCES doctors(id),
    start_time      TIMESTAMPTZ NOT NULL,
    end_time        TIMESTAMPTZ NOT NULL,
    status          slot_status DEFAULT 'available',
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (doctor_id, start_time)
);

CREATE INDEX idx_slots_doctor_time ON appointment_slots(doctor_id, start_time);
CREATE INDEX idx_slots_available ON appointment_slots(status, start_time) WHERE status = 'available';
```

### 2.6 `appointments`

```sql
CREATE TYPE appointment_status AS ENUM (
    'scheduled', 'confirmed', 'cancelled', 'completed', 'no_show'
);

CREATE TABLE appointments (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id          UUID NOT NULL REFERENCES patient_profiles(id),
    doctor_id           UUID NOT NULL REFERENCES doctors(id),
    hospital_id         UUID NOT NULL REFERENCES hospitals(id),
    slot_id             UUID UNIQUE NOT NULL REFERENCES appointment_slots(id),
    conversation_id     UUID REFERENCES conversations(id),
    triage_assessment_id UUID REFERENCES triage_assessments(id),
    status              appointment_status DEFAULT 'scheduled',
    chief_complaint     TEXT,
    notes               TEXT,
    cancelled_at        TIMESTAMPTZ,
    cancellation_reason TEXT,
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_appointments_patient ON appointments(patient_id);
CREATE INDEX idx_appointments_doctor ON appointments(doctor_id);
CREATE INDEX idx_appointments_status ON appointments(status);
```

---

## 3. Conversation & AI Tables

### 3.1 `conversations`

```sql
CREATE TYPE conversation_status AS ENUM ('active', 'completed', 'escalated');

CREATE TABLE conversations (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id      UUID NOT NULL REFERENCES patient_profiles(id),
    status          conversation_status DEFAULT 'active',
    current_agent   VARCHAR(50),
    urgency_level   SMALLINT,
    recommended_specialty VARCHAR(100),
    metadata        JSONB DEFAULT '{}',
    started_at      TIMESTAMPTZ DEFAULT NOW(),
    ended_at        TIMESTAMPTZ
);

CREATE INDEX idx_conversations_patient ON conversations(patient_id);
CREATE INDEX idx_conversations_status ON conversations(status);
```

### 3.2 `messages`

```sql
CREATE TYPE message_role AS ENUM ('user', 'assistant', 'system', 'tool');

CREATE TABLE messages (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id     UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role                message_role NOT NULL,
    content             TEXT NOT NULL,
    tool_calls          JSONB,
    agent_name          VARCHAR(50),
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_messages_conversation ON messages(conversation_id, created_at);
```

### 3.3 `triage_assessments`

```sql
CREATE TABLE triage_assessments (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id     UUID NOT NULL REFERENCES conversations(id),
    patient_id          UUID NOT NULL REFERENCES patient_profiles(id),
    urgency_level       SMALLINT NOT NULL CHECK (urgency_level BETWEEN 1 AND 3),
    urgency_label       VARCHAR(20) NOT NULL,
    recommended_specialty VARCHAR(100),
    symptoms_summary    TEXT NOT NULL,
    reasoning           TEXT NOT NULL,
    confidence_score    DECIMAL(4, 3) NOT NULL,
    follow_up_questions JSONB DEFAULT '[]',
    red_flags           JSONB DEFAULT '[]',
    safety_passed       BOOLEAN DEFAULT TRUE,
    structured_output   JSONB NOT NULL,
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_triage_patient ON triage_assessments(patient_id);
CREATE INDEX idx_triage_urgency ON triage_assessments(urgency_level);
```

### 3.4 `agent_runs`

```sql
CREATE TABLE agent_runs (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id     UUID NOT NULL REFERENCES conversations(id),
    agent_name          VARCHAR(50) NOT NULL,
    input_state         JSONB,
    output_state        JSONB,
    tools_called        JSONB DEFAULT '[]',
    latency_ms          INTEGER,
    token_usage         JSONB,
    status              VARCHAR(20) DEFAULT 'success',
    error_message       TEXT,
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_agent_runs_conversation ON agent_runs(conversation_id);
```

---

## 4. Emergency & Notifications

### 4.1 `emergency_alerts`

```sql
CREATE TYPE alert_status AS ENUM (
    'pending', 'sent', 'acknowledged', 'patient_arrived', 'cancelled'
);

CREATE TABLE emergency_alerts (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id     UUID NOT NULL REFERENCES conversations(id),
    patient_id          UUID NOT NULL REFERENCES patient_profiles(id),
    hospital_id         UUID NOT NULL REFERENCES hospitals(id),
    triage_assessment_id UUID REFERENCES triage_assessments(id),
    patient_name        VARCHAR(255) NOT NULL,
    age                 SMALLINT,
    symptoms            TEXT NOT NULL,
    urgency_level       SMALLINT NOT NULL,
    eta_minutes         INTEGER,
    contact_number      VARCHAR(20),
    packet              JSONB NOT NULL,
    status              alert_status DEFAULT 'pending',
    acknowledged_at     TIMESTAMPTZ,
    acknowledged_by     UUID REFERENCES users(id),
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_emergency_hospital ON emergency_alerts(hospital_id, status);
```

### 4.2 `notifications`

```sql
CREATE TYPE notification_channel AS ENUM ('push', 'sms', 'email', 'dashboard');
CREATE TYPE notification_type AS ENUM (
    'emergency_alert', 'appointment_confirmation',
    'appointment_reminder', 'appointment_cancelled', 'system'
);

CREATE TABLE notifications (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID REFERENCES users(id),
    hospital_id     UUID REFERENCES hospitals(id),
    type            notification_type NOT NULL,
    channel         notification_channel NOT NULL,
    title           VARCHAR(255) NOT NULL,
    body            TEXT NOT NULL,
    payload         JSONB DEFAULT '{}',
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE notification_deliveries (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    notification_id     UUID NOT NULL REFERENCES notifications(id),
    status              VARCHAR(20) DEFAULT 'pending',
    external_id         VARCHAR(255),
    delivered_at        TIMESTAMPTZ,
    failed_at           TIMESTAMPTZ,
    error_message       TEXT,
    created_at          TIMESTAMPTZ DEFAULT NOW()
);
```

---

## 5. Compliance & Security

### 5.1 `consent_records`

```sql
CREATE TABLE consent_records (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id      UUID NOT NULL REFERENCES patient_profiles(id),
    consent_type    VARCHAR(50) NOT NULL,
    version         VARCHAR(20) NOT NULL,
    granted         BOOLEAN NOT NULL,
    ip_address      INET,
    user_agent        TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);
```

### 5.2 `audit_logs`

```sql
CREATE TABLE audit_logs (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    actor_id        UUID REFERENCES users(id),
    actor_role      user_role,
    action          VARCHAR(100) NOT NULL,
    resource_type   VARCHAR(50) NOT NULL,
    resource_id     UUID,
    details         JSONB,
    ip_address      INET,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_audit_actor ON audit_logs(actor_id);
CREATE INDEX idx_audit_resource ON audit_logs(resource_type, resource_id);
CREATE INDEX idx_audit_created ON audit_logs(created_at);
```

---

## 6. Redis Cache Keys (Reference)

| Key Pattern | TTL | Purpose |
|-------------|-----|---------|
| `session:{user_id}` | 24h | JWT session metadata |
| `conversation:{id}:context` | 2h | Active chat context |
| `hospital:rank:{city}:{specialty}` | 15m | Ranked hospital cache |
| `slot:lock:{slot_id}` | 5m | Booking distributed lock |

---

## 7. Migration Strategy

1. Alembic migrations in `backend/alembic/versions/`
2. Seed scripts: `backend/scripts/seed_hospitals.py`, `seed_doctors.py`
3. Zero-downtime: additive columns only in prod; backfill via jobs

---

## 8. Data Retention Policy

| Data Type | Retention |
|-----------|-----------|
| Conversations & messages | 7 years (configurable) |
| Triage assessments | 7 years |
| Audit logs | 10 years |
| Notification delivery logs | 2 years |
| Session cache | Ephemeral |
