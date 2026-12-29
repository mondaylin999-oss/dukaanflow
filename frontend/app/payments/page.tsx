"use client";

import { FormEvent, useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { EmptyState } from "@/components/EmptyState";
import { PageHeader } from "@/components/PageHeader";
import { api, errorMessage, formatINR } from "@/lib/api";

type Payment = { id: number; customer_name: string; amount_paise: number; method: string; paid_at: string };
type Customer = { id: number; name: string; outstanding_paise: number };

export default function PaymentsPage() {
  const [payments, setPayments] = useState<Payment[]>([]);
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [error, setError] = useState("");
  const [form, setForm] = useState({ customer_id: "", amount: "", method: "cash", notes: "" });

  async function load() {
    const [paymentRows, customerRows] = await Promise.all([
      api<Payment[]>("/api/payments"),
      api<Customer[]>("/api/customers"),
    ]);
    setPayments(paymentRows);
    setCustomers(customerRows);
  }

  useEffect(() => {
    load().catch((err) => setError(errorMessage(err)));
  }, []);

  async function record(event: FormEvent) {
    event.preventDefault();
    try {
      await api("/api/payments", {
        method: "POST",
        body: JSON.stringify({ ...form, customer_id: Number(form.customer_id) }),
      });
      setForm({ customer_id: "", amount: "", method: "cash", notes: "" });
      await load();
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  return (
    <AppShell>
      <PageHeader title="Payments" lead="Record cash, UPI, or card payments. This prototype does not connect to a payment gateway." />
      <form onSubmit={record} className="card mt-4 grid gap-3 p-4 md:grid-cols-4">
        <select className="select" value={form.customer_id} onChange={(e) => setForm({ ...form, customer_id: e.target.value })} required>
          <option value="">Customer</option>
          {customers.map((customer) => <option key={customer.id} value={customer.id}>{customer.name} · due {formatINR(customer.outstanding_paise)}</option>)}
        </select>
        <input className="input" placeholder="Amount in rupees" value={form.amount} onChange={(e) => setForm({ ...form, amount: e.target.value })} required />
        <select className="select" value={form.method} onChange={(e) => setForm({ ...form, method: e.target.value })}>
          <option value="cash">Cash</option>
          <option value="upi">UPI</option>
          <option value="card">Card</option>
        </select>
        <button className="btn btn-primary">Record payment</button>
      </form>
      {error ? <p className="mt-3 text-sm text-[var(--danger)]">{error}</p> : null}
      <div className="mt-4 space-y-3">
        {payments.length === 0 ? <EmptyState title="No payments" body="Record a payment when a customer pays." /> : payments.map((payment) => (
          <div key={payment.id} className="card flex flex-wrap items-center justify-between gap-3 p-4">
            <div>
              <p className="font-semibold">{payment.customer_name}</p>
              <p className="text-sm text-[var(--muted)]">{payment.paid_at} · {payment.method}</p>
            </div>
            <p className="font-semibold">{formatINR(payment.amount_paise)}</p>
          </div>
        ))}
      </div>
    </AppShell>
  );
}
