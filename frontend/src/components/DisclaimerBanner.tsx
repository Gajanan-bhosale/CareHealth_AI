import { AlertTriangle } from "lucide-react";

export function DisclaimerBanner({ compact = false }: { compact?: boolean }) {
  const text =
    "CareHealth AI provides navigation and triage assistance only. It does not diagnose, prescribe, or replace doctors. In an emergency, call your local emergency number.";

  if (compact) {
    return (
      <p className="text-xs text-slate-500 border-t border-slate-200 pt-2 mt-2">{text}</p>
    );
  }

  return (
    <div className="flex gap-3 rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">
      <AlertTriangle className="h-5 w-5 shrink-0 text-amber-600" />
      <p>{text}</p>
    </div>
  );
}
