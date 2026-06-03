import { Phone } from "lucide-react";

export function EmergencyBanner() {
  return (
    <div className="rounded-lg border-2 border-emergency-600 bg-emergency-50 p-4">
      <h2 className="text-lg font-bold text-emergency-700">Possible Medical Emergency</h2>
      <p className="mt-1 text-sm text-emergency-700">
        If symptoms are severe, call emergency services immediately (112 / 911).
      </p>
      <a
        href="tel:112"
        className="mt-3 inline-flex items-center gap-2 rounded-md bg-emergency-600 px-4 py-2 text-sm font-semibold text-white hover:bg-emergency-700"
      >
        <Phone className="h-4 w-4" />
        Call Emergency
      </a>
    </div>
  );
}
