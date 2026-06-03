# Compliance & Privacy Design
# CareHealth AI

> Not legal advice. Engage healthcare counsel before launch.

## Positioning

CareHealth AI is a **navigation and triage assistant**, not a Software as a Medical Device (SaMD) for diagnosis. Marketing and UI must consistently reflect this.

## Patient Privacy

| Principle | Implementation |
|-----------|----------------|
| Consent | `consent_records` before triage; versioned policy |
| Minimum necessary | Agents fetch only required profile fields |
| Access control | RBAC + row-level ownership checks |
| Audit | All PHI reads/writes in `audit_logs` |
| Retention | Configurable; default 7y clinical-adjacent data |

## HIPAA Readiness (US)

- BAA with AWS on eligible services
- No PHI in application logs (structured redaction)
- Employee access training + least privilege IAM

## India — DPDP Act Awareness

- Explicit consent for health data processing
- Purpose limitation: navigation only
- Data principal rights: access, correction, erasure requests via support workflow

## Disclaimers

Displayed on: landing, chat start, every triage result, emergency flow.

## Data Retention

See [DATABASE_SCHEMA.md](./DATABASE_SCHEMA.md) §8.

## Clinical Advisory

- Red-flag keyword list reviewed quarterly
- Escalation path to human support for edge cases
