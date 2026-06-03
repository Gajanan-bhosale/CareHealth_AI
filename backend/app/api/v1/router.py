"""API v1 router aggregation."""

from fastapi import APIRouter

from app.api.v1 import appointments, conversations, emergency, hospitals

api_router = APIRouter()
api_router.include_router(conversations.router, prefix="/conversations", tags=["conversations"])
api_router.include_router(hospitals.router, prefix="/hospitals", tags=["hospitals"])
api_router.include_router(emergency.router, prefix="/emergency", tags=["emergency"])
api_router.include_router(appointments.router, prefix="/appointments", tags=["appointments"])
