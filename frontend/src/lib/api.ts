const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export async function startConversation() {
  const res = await fetch(`${API_URL}/conversations`, { method: "POST" });
  if (!res.ok) throw new Error("Failed to start conversation");
  return res.json() as Promise<{ conversation_id: string; disclaimer: string }>;
}

export async function sendMessage(conversationId: string, content: string) {
  const res = await fetch(`${API_URL}/conversations/${conversationId}/messages`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ content }),
  });
  if (!res.ok) throw new Error("Failed to send message");
  return res.json();
}

export async function listHospitals(emergencyOnly = false) {
  const params = new URLSearchParams({
    urgency_level: emergencyOnly ? "1" : "3",
    emergency_only: String(emergencyOnly),
  });
  const res = await fetch(`${API_URL}/hospitals?${params}`);
  if (!res.ok) throw new Error("Failed to load hospitals");
  return res.json();
}

export async function createEmergencyAlert(
  conversationId: string,
  hospitalId: string,
  lat?: number,
  lng?: number
) {
  const res = await fetch(`${API_URL}/emergency/alerts`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      conversation_id: conversationId,
      hospital_id: hospitalId,
      patient_latitude: lat,
      patient_longitude: lng,
    }),
  });
  if (!res.ok) throw new Error("Failed to create alert");
  return res.json();
}

export async function bookAppointment(doctorId: string, slotId: string, complaint?: string) {
  const res = await fetch(`${API_URL}/appointments`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      doctor_id: doctorId,
      slot_id: slotId,
      chief_complaint: complaint,
    }),
  });
  if (!res.ok) throw new Error("Failed to book");
  return res.json();
}
