"use client";

import { AlertCircle, Bed, Users } from "lucide-react";

const SAMPLE_ALERTS = [
  {
    id: "1",
    patient_name: "Raj Kumar",
    age: 67,
    symptoms: "Severe chest pain, sweating",
    urgency_level: 1,
    eta_minutes: 14,
    status: "sent",
  },
];

export default function HospitalDashboard() {
  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b bg-white px-4 py-4">
        <div className="mx-auto max-w-6xl">
          <h1 className="text-xl font-bold">Hospital Dashboard</h1>
          <p className="text-sm text-slate-500">Apollo Multispecialty — Staff view</p>
        </div>
      </header>
      <main className="mx-auto max-w-6xl p-4">
        <div className="grid gap-4 md:grid-cols-3">
          <div className="rounded-xl border bg-white p-4">
            <AlertCircle className="h-8 w-8 text-emergency-600" />
            <p className="mt-2 text-sm text-slate-500">Active Emergency Alerts</p>
            <p className="text-2xl font-bold">{SAMPLE_ALERTS.length}</p>
          </div>
          <div className="rounded-xl border bg-white p-4">
            <Bed className="h-8 w-8 text-brand-600" />
            <p className="mt-2 text-sm text-slate-500">Beds Available</p>
            <p className="text-2xl font-bold">12</p>
          </div>
          <div className="rounded-xl border bg-white p-4">
            <Users className="h-8 w-8 text-brand-600" />
            <p className="mt-2 text-sm text-slate-500">Doctors On Duty</p>
            <p className="text-2xl font-bold">24</p>
          </div>
        </div>

        <section className="mt-8">
          <h2 className="mb-4 text-lg font-semibold">Incoming Emergency Patients</h2>
          <div className="space-y-3">
            {SAMPLE_ALERTS.map((alert) => (
              <div
                key={alert.id}
                className="rounded-xl border-2 border-emergency-200 bg-emergency-50 p-4"
              >
                <div className="flex items-start justify-between">
                  <div>
                    <p className="font-bold text-emergency-800">
                      Level {alert.urgency_level} — {alert.patient_name}, {alert.age}y
                    </p>
                    <p className="mt-1 text-sm">{alert.symptoms}</p>
                    <p className="mt-2 text-sm font-medium">ETA: {alert.eta_minutes} minutes</p>
                  </div>
                  <button
                    type="button"
                    className="rounded-md bg-emergency-600 px-3 py-1 text-sm text-white"
                  >
                    Acknowledge
                  </button>
                </div>
              </div>
            ))}
          </div>
        </section>
      </main>
    </div>
  );
}
