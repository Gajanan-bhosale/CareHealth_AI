# Architecture Diagrams
# CareHealth AI

All diagrams use Mermaid syntax (render in GitHub, Notion, or Mermaid Live).

---

## 1. C4 Context Diagram

```mermaid
C4Context
    title System Context - CareHealth AI

    Person(patient, "Patient", "Seeks care guidance")
    Person(caregiver, "Caregiver", "Assists family member")
    Person(doctor, "Doctor", "Manages appointments")
    Person(hospital_staff, "Hospital Staff", "Receives emergency alerts")

    System(carehealth, "CareHealth AI", "Navigation & triage platform")

    System_Ext(openai, "OpenAI", "LLM inference")
    System_Ext(maps, "Google Maps", "Distance & ETA")
    System_Ext(twilio, "Twilio", "SMS")
    System_Ext(email, "Email Provider", "Transactional email")

    Rel(patient, carehealth, "Chats, books appointments")
    Rel(caregiver, carehealth, "Emergency assistance")
    Rel(doctor, carehealth, "Views schedule")
    Rel(hospital_staff, carehealth, "Acknowledges alerts")
    Rel(carehealth, openai, "Triage reasoning")
    Rel(carehealth, maps, "ETA calculation")
    Rel(carehealth, twilio, "Emergency SMS")
    Rel(carehealth, email, "Notifications")
```

---

## 2. Container Diagram

```mermaid
flowchart TB
    subgraph Clients
        WEB[Next.js Web App]
    end

    subgraph Platform
        API[FastAPI REST]
        WS[WebSocket Gateway]
        ORCH[LangGraph Orchestrator]
        WORK[Notification Workers]
    end

    subgraph Data
        PG[(PostgreSQL)]
        RD[(Redis)]
        MQ[RabbitMQ]
    end

    subgraph External
        GPT[OpenAI API]
        GM[Google Maps]
        TW[Twilio]
    end

    WEB --> API
    WEB --> WS
    API --> ORCH
    ORCH --> GPT
    ORCH --> PG
    ORCH --> RD
    API --> MQ
    MQ --> WORK
    WORK --> TW
    WORK --> PG
    API --> GM
    WS --> RD
```

---

## 3. Emergency Flow Sequence

```mermaid
sequenceDiagram
    autonumber
    participant P as Patient App
    participant API as FastAPI
    participant TG as Triage Agent
    participant HD as Hospital Discovery
    participant EC as Emergency Agent
    participant MQ as RabbitMQ
    participant H as Hospital Dashboard

    P->>API: POST /conversations/{id}/messages
    API->>TG: Analyze symptoms
    TG-->>API: Level 1 CRITICAL + Cardiology
    API-->>P: Emergency UI + disclaimer

    P->>API: GET /hospitals?emergency_only=true
    API->>HD: Rank hospitals
    HD-->>P: Top 5 hospitals with ETA

    P->>API: POST /emergency/alerts
    API->>EC: Build emergency packet
    EC->>API: ETA from Google Maps
    API->>MQ: Publish emergency.alert.created
    MQ->>H: SMS + Dashboard WS
    API-->>P: Navigation URL + packet confirmation
```

---

## 4. Non-Emergency Booking Sequence

```mermaid
sequenceDiagram
    autonumber
    participant P as Patient
    participant API as FastAPI
    participant TG as Triage Agent
    participant DD as Doctor Discovery
    participant BK as Booking Agent
    participant DB as PostgreSQL

    P->>API: "Knee pain for 6 months"
    API->>TG: Triage
    TG-->>API: Level 3, Orthopedics
    API->>DD: Find doctors + slots
    DD-->>P: Ranked doctors

    P->>API: POST /appointments
    API->>BK: Reserve slot (Redis lock)
    BK->>DB: Transaction: book slot
    BK-->>P: Confirmation
    API->>MQ: appointment.booked
```

---

## 5. LangGraph State Machine

```mermaid
stateDiagram-v2
    [*] --> Triage
    Triage --> FollowUp: insufficient_info
    FollowUp --> Triage: answers_received
    Triage --> EmergencyPath: urgency_level_1
    Triage --> UrgentPath: urgency_level_2
    Triage --> RoutinePath: urgency_level_3

    EmergencyPath --> HospitalDiscovery
    HospitalDiscovery --> AwaitHospitalSelection
    AwaitHospitalSelection --> EmergencyCoordination: hospital_selected
    EmergencyCoordination --> Notify
    Notify --> [*]

    UrgentPath --> HospitalDiscovery
    RoutinePath --> DoctorDiscovery
    DoctorDiscovery --> Booking
    Booking --> Notify
```

---

## 6. Data Flow — Triage Assessment

```mermaid
flowchart LR
    A[User Message] --> B[Pre-screen Rules]
    B --> C[GPT Structured Output]
    C --> D{Safety Validator}
    D -->|fail| E[Safe Fallback Response]
    D -->|pass| F{Confidence >= 0.7?}
    F -->|no| G[Generate Follow-ups]
    F -->|yes| H[Save Triage Assessment]
    H --> I[Route by Urgency]
    G --> J[Return to User]
    I --> J
```

---

## 7. Deployment Diagram (Kubernetes)

```mermaid
flowchart TB
    subgraph AWS EKS
        subgraph ns_api[namespace: carehealth-api]
            DEP1[api-deployment x N]
            DEP2[ws-deployment x N]
        end
        subgraph ns_workers[namespace: carehealth-workers]
            W1[notification-worker]
            W2[reminder-worker]
        end
        subgraph ns_ai[namespace: carehealth-ai]
            ORCH[orchestrator-service]
        end
    end

    RDS[(RDS PostgreSQL)]
    REDIS[(ElastiCache)]
    AMQ[(Amazon MQ)]

    DEP1 --> RDS
    DEP1 --> REDIS
    DEP1 --> ORCH
    W1 --> AMQ
    DEP1 --> AMQ
```

---

## 8. Security Boundaries

```mermaid
flowchart TB
    subgraph Public Internet
        USER[Users]
    end

    subgraph DMZ
        WAF[WAF / ALB]
    end

    subgraph Private VPC
        API[API Services]
        DATA[(Encrypted Data Stores)]
    end

    USER -->|TLS 1.3| WAF
    WAF --> API
    API -->|IAM + SG| DATA
```

---

## 9. Folder Structure (Reference)

See repository root `README.md` and:

```
CareHealth_AI/
├── docs/
├── backend/
├── frontend/
├── infrastructure/
└── shared/
```
