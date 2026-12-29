"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { t } from "@/lib/i18n";
import { useAuth } from "@/hooks/useAuth";

export function DemoBanner() {
  const { lang } = useAuth();
  const [label, setLabel] = useState(t(lang, "demoBanner"));
  const [live, setLive] = useState(false);

  useEffect(() => {
    api<{ live_ai_enabled: boolean; label: string }>("/api/ai/status")
      .then((status) => {
        setLive(status.live_ai_enabled);
        setLabel(status.live_ai_enabled ? t(lang, "liveBanner") : status.label);
      })
      .catch(() => setLabel(t(lang, "demoBanner")));
  }, [lang]);

  return (
    <div className={`rounded-2xl border px-4 py-3 text-sm ${live ? "border-emerald-200 bg-emerald-50 text-emerald-900" : "border-amber-200 bg-amber-50 text-amber-950"}`}>
      {label}
    </div>
  );
}
