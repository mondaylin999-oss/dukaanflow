"use client";

import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { EmptyState } from "@/components/EmptyState";
import { PageHeader } from "@/components/PageHeader";
import { api, errorMessage, formatINR } from "@/lib/api";

type Customer = { id: number; name: string; phone: string | null; outstanding_paise: number; total_purchases_paise: number };

export default function CustomersPage() {
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [error, setError] = useState("");
  const [form, setForm] = useState({ name: "", phone: "", address: "", notes: "" });

  async function load() {
    setCustomers(await api<Customer[]>("/api/customers"));
  }

  useEffect(() => {
    load().catch((err) => setError(errorMessage(err)));
  }, []);

  async function createCustomer(event: FormEvent) {
    event.preventDefault();
    try {
      await api("/api/customers", { method: "POST", body: JSON.stringify(form) });
      setForm({ name: "", phone: "", address: "", notes: "" });
      await load();
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  return (
    <AppShell>
      <PageHeader title="Customers" lead="Keep shop contacts and outstanding balances in one place." />
      <form onSubmit={createCustomer} className="card mt-4 grid gap-3 p-4 md:grid-cols-2">
        <input className="input" placeholder="Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
        <input className="input" placeholder="Phone" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
        <input className="input" placeholder="Address" value={form.address} onChange={(e) => setForm({ ...form, address: e.target.value })} />
        <input className="input" placeholder="Notes" value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} />
        <button className="btn btn-primary md:col-span-2">Add customer</button>
      </form>
      {error ? <p className="mt-3 text-sm text-[var(--danger)]">{error}</p> : null}
      <div className="mt-4 space-y-3">
        {customers.length === 0 ? <EmptyState title="No customers" body="Add a customer before creating orders." /> : customers.map((customer) => (
          <Link key={customer.id} href={`/customers/${customer.id}`} className="card flex flex-wrap items-center justify-between gap-3 p-4 transition hover:-translate-y-0.5">
            <div>
              <p className="font-semibold">{customer.name}</p>
              <p className="text-sm text-[var(--muted)]">{customer.phone || "No phone saved"}</p>
            </div>
            <p className="font-semibold">{formatINR(customer.outstanding_paise)} due</p>
          </Link>
        ))}
      </div>
    </AppShell>
  );
}
