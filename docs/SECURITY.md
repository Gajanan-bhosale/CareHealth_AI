# Security Architecture
# CareHealth AI

## Authentication

- **JWT** access tokens (1h) + refresh tokens (7d)
- **bcrypt** password hashing (passlib)
- Token payload: `sub` (user UUID), `role`, `exp`

## RBAC Roles

| Role | Permissions |
|------|-------------|
| `patient` | Own profile, conversations, appointments, emergency alerts |
| `doctor` | Own schedule, assigned patients |
| `hospital_staff` | Hospital alerts, bed updates, acknowledge emergencies |
| `admin` | Hospital/doctor CRUD, slot generation |

## API Security

- HTTPS only in production (TLS 1.3)
- CORS allowlist
- Rate limiting (see API_SPEC.md)
- Pydantic input validation
- OWASP security headers via middleware

## Data Protection

- Encryption at rest: RDS, S3 (AWS KMS)
- Encryption in transit: TLS
- Secrets: AWS Secrets Manager (not `.env` in prod)
- PHI access logged to `audit_logs`

## AI Safety

- Output validator blocks diagnosis/prescription patterns
- Tool-grounded hospital/doctor data (no hallucinated facilities)
- High-sensitivity rule-based fallback for emergencies

## Incident Response

- PagerDuty on auth failure spikes, notification delivery failures
- Runbook: rotate JWT secret, revoke sessions via Redis flush pattern `session:*`
