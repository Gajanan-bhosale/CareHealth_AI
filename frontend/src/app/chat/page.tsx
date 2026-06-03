"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { Send, Loader2 } from "lucide-react";
import { DisclaimerBanner } from "@/components/DisclaimerBanner";
import { EmergencyBanner } from "@/components/EmergencyBanner";
import {
  createEmergencyAlert,
  listHospitals,
  sendMessage,
  startConversation,
} from "@/lib/api";

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

interface TriageInfo {
  urgency_level: number;
  urgency_label: string;
  recommended_specialty?: string;
  confidence_score: number;
}

export default function ChatPage() {
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [triage, setTriage] = useState<TriageInfo | null>(null);
  const [hospitals, setHospitals] = useState<
    { id: string; name: string; eta_minutes: number; distance_km: number }[]
  >([]);
  const [disclaimer, setDisclaimer] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    startConversation().then((data) => {
      setConversationId(data.conversation_id);
      setDisclaimer(data.disclaimer);
      setMessages([
        {
          role: "assistant",
          content:
            "Hello, I'm your CareHealth navigation assistant. Please describe your symptoms or health concern, and I'll help guide you to appropriate care.",
        },
      ]);
    });
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = useCallback(async () => {
    if (!input.trim() || !conversationId || loading) return;
    const text = input.trim();
    setInput("");
    setMessages((m) => [...m, { role: "user", content: text }]);
    setLoading(true);
    try {
      const res = await sendMessage(conversationId, text);
      setMessages((m) => [...m, { role: "assistant", content: res.content }]);
      if (res.triage) {
        setTriage(res.triage);
        if (res.triage.urgency_level === 1) {
          const hospRes = await listHospitals(true);
          setHospitals(hospRes.hospitals || []);
        }
      }
    } catch {
      setMessages((m) => [
        ...m,
        { role: "assistant", content: "Sorry, something went wrong. Please try again." },
      ]);
    } finally {
      setLoading(false);
    }
  }, [conversationId, input, loading]);

  const selectHospital = async (hospitalId: string) => {
    if (!conversationId) return;
    setLoading(true);
    try {
      const alert = await createEmergencyAlert(conversationId, hospitalId);
      setMessages((m) => [
        ...m,
        {
          role: "assistant",
          content: `Emergency alert sent. ETA: ${alert.eta_minutes} minutes. ${
            alert.navigation_url ? "Navigation link is ready in your dashboard." : ""
          }`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen flex-col bg-slate-100">
      <header className="border-b bg-white px-4 py-3">
        <div className="mx-auto flex max-w-3xl items-center justify-between">
          <Link href="/" className="font-semibold text-brand-700">
            ← CareHealth AI
          </Link>
          <span className="text-sm text-slate-500">Triage Chat</span>
        </div>
      </header>

      <div className="mx-auto flex w-full max-w-3xl flex-1 flex-col p-4">
        {triage?.urgency_level === 1 && (
          <div className="mb-4">
            <EmergencyBanner />
          </div>
        )}

        <div className="flex-1 space-y-4 overflow-y-auto rounded-xl border bg-white p-4 shadow-sm">
          {messages.map((msg, i) => (
            <div
              key={i}
              className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
            >
              <div
                className={`max-w-[85%] rounded-2xl px-4 py-2 text-sm whitespace-pre-wrap ${
                  msg.role === "user"
                    ? "bg-brand-600 text-white"
                    : "bg-slate-100 text-slate-800"
                }`}
              >
                {msg.content}
              </div>
            </div>
          ))}
          {loading && (
            <div className="flex items-center gap-2 text-sm text-slate-500">
              <Loader2 className="h-4 w-4 animate-spin" />
              Analyzing...
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        {triage && (
          <div className="mt-3 rounded-lg border bg-white p-3 text-sm">
            <p>
              <strong>Urgency:</strong> {triage.urgency_label} (Level {triage.urgency_level})
            </p>
            {triage.recommended_specialty && (
              <p>
                <strong>Specialty:</strong> {triage.recommended_specialty}
              </p>
            )}
            <p>
              <strong>Confidence:</strong> {(triage.confidence_score * 100).toFixed(0)}%
            </p>
          </div>
        )}

        {hospitals.length > 0 && (
          <div className="mt-3 space-y-2">
            <p className="text-sm font-semibold">Select emergency hospital:</p>
            {hospitals.map((h) => (
              <button
                key={h.id}
                type="button"
                onClick={() => selectHospital(h.id)}
                className="w-full rounded-lg border bg-white p-3 text-left text-sm hover:border-brand-500"
              >
                <span className="font-medium">{h.name}</span>
                <span className="text-slate-500">
                  {" "}
                  — {h.distance_km} km, ETA ~{h.eta_minutes} min
                </span>
              </button>
            ))}
          </div>
        )}

        <div className="mt-4 flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSend()}
            placeholder="Describe your symptoms..."
            className="flex-1 rounded-lg border px-4 py-2 text-sm focus:border-brand-500 focus:outline-none"
          />
          <button
            type="button"
            onClick={handleSend}
            disabled={loading}
            className="rounded-lg bg-brand-600 p-2 text-white hover:bg-brand-700 disabled:opacity-50"
          >
            <Send className="h-5 w-5" />
          </button>
        </div>

        <div className="mt-4">
          <DisclaimerBanner compact />
          {disclaimer && !disclaimer.includes("navigation") && (
            <p className="sr-only">{disclaimer}</p>
          )}
        </div>
      </div>
    </div>
  );
}
