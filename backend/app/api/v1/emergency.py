"""Emergency alert endpoints."""

from uuid import uuid4

from fastapi import APIRouter

from app.schemas.emergency import CreateEmergencyAlertRequest, EmergencyAlertResponse, EmergencyPacket

router = APIRouter()

_alerts: dict[str, dict] = {}


@router.post("/alerts", response_model=EmergencyAlertResponse)
async def create_emergency_alert(body: CreateEmergencyAlertRequest):
    """Create emergency alert and notify hospital (queued in production)."""
    alert_id = str(uuid4())
    packet = EmergencyPacket(
        patient_name="Patient",
        age=65,
        symptoms="Severe chest pain with sweating",
        urgency_level=1,
        eta_minutes=14,
        contact_number="+919876543210",
        location={
            "lat": body.patient_latitude or 19.0760,
            "lng": body.patient_longitude or 72.8777,
        },
    )

    nav_url = None
    if body.patient_latitude and body.patient_longitude:
        nav_url = (
            f"https://www.google.com/maps/dir/?api=1"
            f"&destination={body.patient_latitude},{body.patient_longitude}"
        )

    _alerts[alert_id] = {"status": "sent", "packet": packet.model_dump()}
    # Production: publish to RabbitMQ → SMS, email, dashboard WebSocket

    return EmergencyAlertResponse(
        alert_id=alert_id,
        status="sent",
        eta_minutes=packet.eta_minutes,
        packet=packet,
        navigation_url=nav_url,
    )


@router.get("/alerts")
async def list_alerts():
    return {"alerts": list(_alerts.values())}
