"""Appointment booking endpoints."""

from uuid import uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()

_appointments: dict[str, dict] = {}
_booked_slots: set[str] = set()


class CreateAppointmentRequest(BaseModel):
    doctor_id: str
    slot_id: str
    conversation_id: str | None = None
    chief_complaint: str | None = None


class AppointmentResponse(BaseModel):
    appointment_id: str
    status: str
    doctor_id: str
    slot_id: str
    message: str


@router.post("", response_model=AppointmentResponse)
async def create_appointment(body: CreateAppointmentRequest):
    if body.slot_id in _booked_slots:
        raise HTTPException(status_code=409, detail="Slot unavailable")

    _booked_slots.add(body.slot_id)
    appt_id = str(uuid4())
    _appointments[appt_id] = {
        "id": appt_id,
        "doctor_id": body.doctor_id,
        "slot_id": body.slot_id,
        "status": "scheduled",
        "chief_complaint": body.chief_complaint,
    }

    return AppointmentResponse(
        appointment_id=appt_id,
        status="scheduled",
        doctor_id=body.doctor_id,
        slot_id=body.slot_id,
        message="Appointment confirmed. Reminders will be sent 24h and 1h before.",
    )


@router.get("")
async def list_appointments():
    return {"appointments": list(_appointments.values())}
