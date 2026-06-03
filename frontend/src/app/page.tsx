import Link from "next/link";
import { Activity, Calendar, Hospital, MessageCircle } from "lucide-react";
import { DisclaimerBanner } from "@/components/DisclaimerBanner";

export default function HomePage() {
  return (
    <div className="min-h-screen">
      <header className="border-b bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4">
          <div className="flex items-center gap-2">
            <Activity className="h-8 w-8 text-brand-600" />
            <span className="text-xl font-bold text-brand-700">CareHealth AI</span>
          </div>
          <nav className="flex gap-4 text-sm font-medium">
            <Link href="/chat" className="text-brand-600 hover:underline">
              Start Triage
            </Link>
            <Link href="/dashboard/patient" className="text-slate-600 hover:text-brand-600">
              Patient
            </Link>
            <Link href="/dashboard/hospital" className="text-slate-600 hover:text-brand-600">
              Hospital
            </Link>
            <Link href="/dashboard/doctor" className="text-slate-600 hover:text-brand-600">
              Doctor
            </Link>
          </nav>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-16">
        <section className="text-center">
          <h1 className="text-4xl font-bold tracking-tight text-slate-900 md:text-5xl">
            Healthcare Navigation &amp; Triage
          </h1>
          <p className="mx-auto mt-4 max-w-2xl text-lg text-slate-600">
            Understand your symptoms, get urgency guidance, find the right specialty, and reach
            hospitals and doctors faster — without diagnosis or prescriptions.
          </p>
          <Link
            href="/chat"
            className="mt-8 inline-flex items-center gap-2 rounded-lg bg-brand-600 px-6 py-3 font-semibold text-white shadow hover:bg-brand-700"
          >
            <MessageCircle className="h-5 w-5" />
            Talk to the Agent
          </Link>
        </section>

        <section className="mt-16 grid gap-6 md:grid-cols-3">
          {[
            {
              icon: MessageCircle,
              title: "AI Triage",
              desc: "Multi-step reasoning with follow-up questions and confidence scores.",
            },
            {
              icon: Hospital,
              title: "Smart Routing",
              desc: "Ranked hospitals by specialty, distance, emergency capability, and insurance.",
            },
            {
              icon: Calendar,
              title: "Booking",
              desc: "Routine appointments with reminders for non-emergency care.",
            },
          ].map(({ icon: Icon, title, desc }) => (
            <div key={title} className="rounded-xl border bg-white p-6 shadow-sm">
              <Icon className="h-10 w-10 text-brand-600" />
              <h3 className="mt-4 text-lg font-semibold">{title}</h3>
              <p className="mt-2 text-sm text-slate-600">{desc}</p>
            </div>
          ))}
        </section>

        <div className="mt-12">
          <DisclaimerBanner />
        </div>
      </main>
    </div>
  );
}
