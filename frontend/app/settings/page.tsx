"use client";

import { FormEvent, useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { PageHeader } from "@/components/PageHeader";
import { api, errorMessage } from "@/lib/api";
import { useAuth } from "@/hooks/useAuth";

type Settings = {
  business_name: string;
  language: string;
  low_stock_alerts: boolean;
  timezone: string;
  supported_languages: string[];
};

export default function SettingsPage() {
  const { setLang, refresh } = useAuth();
  const [settings, setSettings] = useState<Settings | null>(null);
  const [error, setError] = useState("");
  const [saved, setSaved] = useState("");

  useEffect(() => {
    api<Settings>("/api/settings").then(setSettings).catch((err) => setError(errorMessage(err)));
  }, []);

  async function save(event: FormEvent) {
    event.preventDefault();
    if (!settings) return;
    try {
      const updated = await api<Settings>("/api/settings", {
        method: "PATCH",
        body: JSON.stringify(settings),
      });
      setSettings(updated);
      setLang(updated.language === "hi" ? "hi" : "en");
      await refresh();
      setSaved("Settings saved.");
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  return (
    <AppShell>
      <PageHeader title="Settings" lead="Update the shop name, language, and alerts." />
      {error ? <p className="mt-3 text-sm text-[var(--danger)]">{error}</p> : null}
      {!settings ? <p className="mt-4">Loading settings...</p> : (
        <form onSubmit={save} className="card mt-4 max-w-xl space-y-4 p-5">
          <label className="block text-sm font-medium">Business name
            <input className="input mt-1" value={settings.business_name} onChange={(e) => setSettings({ ...settings, business_name: e.target.value })} />
          </label>
          <label className="block text-sm font-medium">Language
            <select className="select mt-1" value={settings.language} onChange={(e) => setSettings({ ...settings, language: e.target.value })}>
              <option value="en">English</option>
              <option value="hi">हिन्दी</option>
            </select>
          </label>
          <p className="text-sm text-[var(--muted)]">Supported interface languages: English and Hindi. Other languages fall back to English.</p>
          <label className="block text-sm font-medium">Timezone
            <input className="input mt-1" value={settings.timezone} onChange={(e) => setSettings({ ...settings, timezone: e.target.value })} />
          </label>
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" checked={settings.low_stock_alerts} onChange={(e) => setSettings({ ...settings, low_stock_alerts: e.target.checked })} />
            Show low-stock alerts
          </label>
          <button className="btn btn-primary">Save settings</button>
          {saved ? <p className="text-sm text-[var(--success)]">{saved}</p> : null}
        </form>
      )}
    </AppShell>
  );
}
