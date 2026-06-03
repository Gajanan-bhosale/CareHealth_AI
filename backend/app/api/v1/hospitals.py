"""Hospital discovery endpoints."""

from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.agents.hospital_discovery import SAMPLE_HOSPITALS
from app.services.ranking import RankingContext, rank_hospitals

router = APIRouter()


class HospitalListItem(BaseModel):
    id: str
    name: str
    distance_km: float
    rank_score: float
    has_emergency_services: bool
    rating: float
    eta_minutes: int


class HospitalListResponse(BaseModel):
    hospitals: list[HospitalListItem]


@router.get("", response_model=HospitalListResponse)
async def list_hospitals(
    specialty: str = Query(default="Emergency Medicine"),
    urgency_level: int = Query(default=3, ge=1, le=3),
    emergency_only: bool = Query(default=False),
):
    candidates = list(SAMPLE_HOSPITALS)
    if emergency_only or urgency_level == 1:
        candidates = [h for h in candidates if h.has_emergency_services]

    context = RankingContext(specialty=specialty, urgency_level=urgency_level)
    ranked = rank_hospitals(candidates, context)

    hospitals = [
        HospitalListItem(
            id=h.id,
            name=h.name,
            distance_km=h.distance_km,
            rank_score=round(score, 3),
            has_emergency_services=h.has_emergency_services,
            rating=h.rating,
            eta_minutes=int(h.distance_km * 3 + 5),
        )
        for h, score in ranked
    ]
    return HospitalListResponse(hospitals=hospitals)
