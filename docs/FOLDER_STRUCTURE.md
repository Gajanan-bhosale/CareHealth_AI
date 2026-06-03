# Project Folder Structure

```
CareHealth_AI/
├── docs/                          # Architecture & product documentation
│   ├── PRD.md
│   ├── SYSTEM_DESIGN.md
│   ├── DATABASE_SCHEMA.md
│   ├── API_SPEC.md
│   ├── ARCHITECTURE.md            # Mermaid diagrams
│   ├── MULTI_AGENT_WORKFLOWS.md
│   ├── USER_FLOWS.md
│   ├── ROADMAP.md
│   └── FOLDER_STRUCTURE.md
│
├── backend/                       # FastAPI + LangGraph
│   ├── app/
│   │   ├── main.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── security.py
│   │   ├── api/v1/
│   │   │   ├── router.py
│   │   │   ├── conversations.py
│   │   │   ├── hospitals.py
│   │   │   ├── emergency.py
│   │   │   └── appointments.py
│   │   ├── agents/                # Multi-agent orchestration
│   │   │   ├── supervisor.py
│   │   │   ├── state.py
│   │   │   ├── triage.py
│   │   │   ├── hospital_discovery.py
│   │   │   ├── doctor_discovery.py
│   │   │   └── emergency_coordination.py
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── ranking.py
│   │   │   └── safety.py
│   │   ├── models/                # SQLAlchemy (to implement)
│   │   ├── db/                      # Session, migrations
│   │   └── workers/                 # RabbitMQ consumers (to implement)
│   ├── tests/
│   ├── alembic/                   # DB migrations (to implement)
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/                      # Next.js 15 + TypeScript + Tailwind
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx           # Landing
│   │   │   ├── chat/              # Triage chat
│   │   │   └── dashboard/
│   │   │       ├── patient/
│   │   │       ├── hospital/
│   │   │       └── doctor/
│   │   ├── components/
│   │   └── lib/api.ts
│   ├── package.json
│   └── Dockerfile
│
├── infrastructure/
│   └── kubernetes/
│
├── shared/                        # OpenAPI client types (optional)
├── docker-compose.yml
├── .env.example
└── README.md
```
