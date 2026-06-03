# Development Roadmap
# CareHealth AI

**Total Estimated Timeline:** 22 weeks to GA  
**Team Assumption:** 2 backend, 2 frontend, 1 ML, 1 DevOps, 1 PM, 1 UX, 1 healthcare consultant

---

## Phase 0 — Foundation (Weeks 1–2)

| Task | Owner | Deliverable |
|------|-------|-------------|
| Repo setup, CI/CD | DevOps | GitHub Actions, Docker Compose |
| DB migrations | Backend | Alembic v001 core tables |
| Auth + RBAC | Backend | JWT, roles |
| Design system | Frontend | Tailwind tokens, components |
| Legal review draft | PM + Consultant | Disclaimer copy |

**Exit criteria:** User can register/login; empty dashboards render.

---

## Phase 1 — MVP Triage (Weeks 3–5)

| Task | Owner | Deliverable |
|------|-------|-------------|
| LangGraph supervisor skeleton | ML/Backend | Orchestrator wired |
| Triage Agent + structured output | ML | Pydantic schemas, safety validator |
| Conversation API | Backend | POST messages, history |
| Chat UI | Frontend | Streaming messages, disclaimer |
| Seed data | Backend | 20 hospitals, 50 doctors (Mumbai/Delhi) |
| Audit logging | Backend | PHI access logs |

**Exit criteria:** Chest pain → Level 1; knee pain → Level 3 + orthopedics.

---

## Phase 2 — Discovery & Ranking (Weeks 6–8)

| Task | Owner | Deliverable |
|------|-------|-------------|
| Hospital Discovery Agent | Backend | Search + rank API |
| Doctor Discovery Agent | Backend | Specialty filter + slots |
| Google Maps integration | Backend | Distance + ETA |
| Hospital list UI | Frontend | Map/list, filters |
| Redis caching | Backend | Rank cache 15m |

**Exit criteria:** Ranked hospitals with ETA for emergency case.

---

## Phase 3 — Emergency System (Weeks 9–11)

| Task | Owner | Deliverable |
|------|-------|-------------|
| Emergency Coordination Agent | Backend | Packet builder |
| RabbitMQ + workers | Backend | SMS, email, dashboard |
| Twilio integration | Backend | SMS delivery |
| Hospital dashboard alerts | Frontend | Real-time WS |
| Emergency flow UI | Frontend | Red banner, hospital pick |

**Exit criteria:** Alert reaches hospital dashboard < 10s p95.

---

## Phase 4 — Booking (Weeks 12–14)

| Task | Owner | Deliverable |
|------|-------|-------------|
| Booking Agent + slot locks | Backend | Transactions |
| Appointment APIs | Backend | CRUD, reschedule |
| Booking UI | Frontend | Calendar, confirmation |
| Reminder worker | Backend | 24h/1h cron |

**Exit criteria:** End-to-end routine booking works.

---

## Phase 5 — Dashboards & Profiles (Weeks 15–17)

| Task | Owner | Deliverable |
|------|-------|-------------|
| Patient profile CRUD | Full stack | Insurance, contacts |
| Patient dashboard | Frontend | Appointments, history |
| Doctor dashboard | Frontend | Schedule view |
| Hospital admin | Frontend | Bed availability |
| Consent management | Backend | consent_records |

---

## Phase 6 — Hardening (Weeks 18–20)

| Task | Owner | Deliverable |
|------|-------|-------------|
| Load testing | DevOps | 10K session target |
| Security audit | Security | Pen test remediation |
| HIPAA readiness checklist | Consultant | Gap analysis |
| Observability | DevOps | Grafana dashboards |
| E2E tests | QA | Playwright suite |

---

## Phase 7 — Production Launch (Weeks 21–22)

| Task | Owner | Deliverable |
|------|-------|-------------|
| EKS production | DevOps | Blue/green deploy |
| Runbooks | DevOps | Incident response |
| Pilot hospitals (3) | PM | Go-live |
| Monitoring & on-call | DevOps | PagerDuty |

---

## Backlog (Post-GA)

- Telemedicine video
- Multi-language (Hindi, Tamil, Telugu)
- WhatsApp channel
- FHIR integration for hospital EHR
- Wearable vitals ingestion
- AI voice agent
- Insurance pre-authorization helper

---

## Sprint Mapping (Agile)

| Sprint | Focus |
|--------|-------|
| S1–S2 | Foundation |
| S3–S5 | Triage MVP |
| S6–S8 | Discovery |
| S9–S11 | Emergency |
| S12–S14 | Booking |
| S15–S17 | Dashboards |
| S18–S20 | Hardening |
| S21–S22 | Launch |

---

## Definition of Done (Global)

- Unit tests > 80% on critical paths
- OpenAPI updated
- Audit log on PHI mutations
- Disclaimer on user-facing triage
- No diagnostic/prescription language in agent outputs (automated test)
