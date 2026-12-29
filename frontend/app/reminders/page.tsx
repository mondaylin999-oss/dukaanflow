"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { EmptyState } from "@/components/EmptyState";
import { PageHeader } from "@/components/PageHeader";
import { api, errorMessage } from "@/lib/api";

type Reminder = { id: number; reminder_type: string; title: string; message: string; status: string; due_at: string };

export default function RemindersPage() {
  const [reminders, setReminders] = useState<Reminder[]>([]);
  const [error, setError] = useState("");

  async function load() {
    setReminders(await api<Reminder[]>("/api/reminders"));
  }

  useEffect(() => {
    load().catch((err) => setError(errorMessage(err)));
  }, []);

  async function markDone(id: number) {
    await api(`/api/reminders/${id}`, { method: "PATCH", body: JSON.stringify({ status: "done" }) });
    await load();
  }

  return (
    <AppShell>
      <PageHeader title="Reminders" lead="In-app reminders only. SMS or WhatsApp messages are not sent." />
      {error ? <p className="mt-3 text-sm text-[var(--danger)]">{error}</p> : null}
      <div className="mt-4 space-y-3">
        {reminders.length === 0 ? <EmptyState title="No reminders" body="Reminders appear for deliveries, pending orders, low stock, and outstanding payments." /> : reminders.map((reminder) => (
          <div key={reminder.id} className="card p-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="font-semibold">{reminder.title}</p>
                <p className="text-sm text-[var(--muted)]">{reminder.reminder_type} · {reminder.status} · {reminder.due_at}</p>
                <p className="mt-2 text-sm">{reminder.message}</p>
              </div>
              {reminder.status === "open" ? <button className="btn btn-secondary" onClick={() => markDone(reminder.id)}>Mark done</button> : <span className="badge">Done</span>}
            </div>
          </div>
        ))}
      </div>
    </AppShell>
  );
}
