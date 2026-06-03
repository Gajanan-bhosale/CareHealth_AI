import Link from "next/link";
import { Calendar, FileText, Bell, MessageCircle } from "lucide-react";

export default function PatientDashboard() {
  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b bg-white px-4 py-4">
        <div className="mx-auto flex max-w-5xl items-center justify-between">
          <h1 className="text-xl font-bold">Patient Dashboard</h1>
          <Link href="/chat" className="text-sm text-brand-600 hover:underline">
            New Triage
          </Link>
        </div>
      </header>
      <main className="mx-auto max-w-5xl p-4">
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {[
            { icon: MessageCircle, label: "Symptom History", value: "3 sessions" },
            { icon: Calendar, label: "Appointments", value: "1 upcoming" },
            { icon: FileText, label: "Reports", value: "—" },
            { icon: Bell, label: "Notifications", value: "2 unread" },
          ].map(({ icon: Icon, label, value }) => (
            <div key={label} className="rounded-xl border bg-white p-4 shadow-sm">
              <Icon className="h-8 w-8 text-brand-600" />
              <p className="mt-2 text-sm text-slate-500">{label}</p>
              <p className="text-lg font-semibold">{value}</p>
            </div>
          ))}
        </div>
        <section className="mt-8 rounded-xl border bg-white p-6">
          <h2 className="font-semibold">Upcoming Appointment</h2>
          <p className="mt-2 text-sm text-slate-600">
            Dr. Ananya Sharma — Orthopedics — Apollo Hospital — Sample data
          </p>
        </section>
      </main>
    </div>
  );
}
