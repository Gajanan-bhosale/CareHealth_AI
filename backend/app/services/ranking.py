"""Smart Hospital Ranking Engine."""

from dataclasses import dataclass


@dataclass
class RankingContext:
    specialty: str
    urgency_level: int
    insurance: str | None = None
    max_radius_km: float = 25.0
    patient_lat: float | None = None
    patient_lng: float | None = None


@dataclass
class HospitalCandidate:
    id: str
    name: str
    distance_km: float
    rating: float
    bed_availability: int
    insurance_accepted: list[str]
    has_emergency_services: bool
    departments: list[str]


def specialty_match_score(specialty: str, departments: list[str]) -> float:
    specialty_lower = specialty.lower()
    dept_lower = [d.lower() for d in departments]
    if specialty_lower in dept_lower:
        return 1.0
    partial = any(specialty_lower in d or d in specialty_lower for d in dept_lower)
    return 0.5 if partial else 0.3


def distance_score(distance_km: float, max_radius_km: float) -> float:
    if distance_km <= 0:
        return 1.0
    return max(0.0, 1.0 - (distance_km / max_radius_km))


def rank_hospital(hospital: HospitalCandidate, context: RankingContext) -> float:
    """Weighted ranking algorithm per PRD."""
    spec = specialty_match_score(context.specialty, hospital.departments)
    dist = distance_score(hospital.distance_km, context.max_radius_km)
    availability = min(1.0, hospital.bed_availability / 10) if context.urgency_level <= 2 else 0.5
    rating = hospital.rating / 5.0
    insurance = (
        1.0
        if context.insurance and context.insurance in hospital.insurance_accepted
        else 0.0
    )
    emergency_bonus = (
        0.15 if context.urgency_level == 1 and hospital.has_emergency_services else 0.0
    )

    return (
        0.30 * spec
        + 0.25 * dist
        + 0.20 * availability
        + 0.15 * rating
        + 0.10 * insurance
        + emergency_bonus
    )


def rank_hospitals(
    hospitals: list[HospitalCandidate], context: RankingContext
) -> list[tuple[HospitalCandidate, float]]:
    scored = [(h, rank_hospital(h, context)) for h in hospitals]
    return sorted(scored, key=lambda x: x[1], reverse=True)
