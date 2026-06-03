import { Calendar, Clock, User } from "lucide-react";

const APPOINTMENTS = [
  {
    time: "10:00 AM",
    patient: "Priya S.",
    complaint: "Knee pain — 6 months",
    status: "confirmed",
  },
  {
    time: "11:30 AM",
    patient: "Amit K.",
    complaint: "Follow-up — ACL recovery",
    status: "confirmed",
  },
];

export default function DoctorDashboard() {
  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b bg-white px-4 py-4">
        <div className="mx-auto max-w-5xl">
          <h1 className="text-xl font-bold">Doctor Dashboard</h1>
          <p className="text-sm text-slate-500">Dr. Ananya Sharma — Orthopedics</p>
        </div>
      </header>
      <main className="mx-auto max-w-5xl p-4">
        <div className="grid gap-4 md:grid-cols-3">
          <div className="rounded-xl border bg-white p-4">
            <Calendar className="h-8 w-8 text-brand-600" />
            <p className="mt-2 text-sm text-slate-500">Today&apos;s Appointments</p>
            <p className="text-2xl font-bold">{APPOINTMENTS.length}</p>
          </div>
          <div className="rounded-xl border bg-white p-4">
            <User className="h-8 w-8 text-brand-600" />
            <p className="mt-2 text-sm text-slate-500">Patients This Week</p>
            <p className="text-2xl font-bold">18</p>
          </div>
          <div className="rounded-xl border bg-white p-4">
            <Clock className="h-8 w-8 text-brand-600" />
            <p className="mt-2 text-sm text-slate-500">Next Slot</p>
            <p className="text-2xl font-bold">2:00 PM</p>
          </div>
        </div>

        <section className="mt-8 rounded-xl border bg-white">
          <h2 className="border-b p-4 font-semibold">Today&apos;s Schedule</h2>
          <ul className="divide-y">
            {APPOINTMENTS.map((apt, i) => (
              <li key={i} className="flex items-center justify-between p-4">
                <div>
                  <p className="font-medium">{apt.time} — {apt.patient}</p>
                  <p className="text-sm text-slate-500">{apt.complaint}</p>
                </div>
                <span className="rounded-full bg-green-100 px-2 py-1 text-xs text-green-800">
                  {apt.status}
                </span>
              </li>
            ))}
          </ul>
        </section>
      </main>
    </div>
  );
}
