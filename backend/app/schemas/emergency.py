"""Emergency alert schemas."""

from pydantic import BaseModel, Field


class EmergencyPacket(BaseModel):
    patient_name: str
    age: int | None = None
    symptoms: str
    urgency_level: int = Field(..., ge=1, le=3)
    eta_minutes: int | None = None
    contact_number: str | None = None
    conversation_summary: str | None = None
    location: dict[str, float] | None = None


class CreateEmergencyAlertRequest(BaseModel):
    conversation_id: str
    hospital_id: str
    patient_latitude: float | None = None
    patient_longitude: float | None = None


class EmergencyAlertResponse(BaseModel):
    alert_id: str
    status: str
    eta_minutes: int | None
    packet: EmergencyPacket
    navigation_url: str | None = None
