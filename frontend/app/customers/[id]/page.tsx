"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { PageHeader } from "@/components/PageHeader";
import { api, errorMessage, formatINR } from "@/lib/api";
import { useRecordId } from "@/lib/recordId";

type Detail = {
  id: number;
  name: string;
  phone: string | null;
  address: string | null;
  notes: string | null;
  total_purchases_paise: number;
  total_payments_paise: number;
  outstanding_paise: number;
  orders: { id: number; order_number: string; status: string; total_paise: number }[];
  payments: { id: number; amount_paise: number; method: string; paid_at: string }[];
};

export default function CustomerDetailPage() {
  const id = useRecordId();
  const [customer, setCustomer] = useState<Detail | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!id) return;
    api<Detail>(`/api/customers/${id}`).then(setCustomer).catch((err) => setError(errorMessage(err)));
  }, [id]);

  return (
    <AppShell>
      {error ? <p className="text-[var(--danger)]">{error}</p> : null}
      {!customer ? <p>Loading customer...</p> : (
        <>
          <PageHeader title={customer.name} lead={`${customer.phone || "No phone"} · ${customer.address || "No address"}`} />
          <p className="mt-2 text-sm">{customer.notes || "No notes"}</p>
          <div className="mt-4 grid gap-4 md:grid-cols-3">
            <div className="card metric-card p-4 pl-5"><p className="text-sm text-[var(--muted)]">Total purchases</p><p className="text-2xl font-bold">{formatINR(customer.total_purchases_paise)}</p></div>
            <div className="card metric-card p-4 pl-5"><p className="text-sm text-[var(--muted)]">Total payments</p><p className="text-2xl font-bold">{formatINR(customer.total_payments_paise)}</p></div>
            <div className="card metric-card p-4 pl-5"><p className="text-sm text-[var(--muted)]">Outstanding</p><p className="text-2xl font-bold">{formatINR(customer.outstanding_paise)}</p></div>
          </div>
          <div className="mt-6 grid gap-4 lg:grid-cols-2">
            <section className="card p-4">
              <h2 className="font-semibold">Order history</h2>
              <ul className="mt-3 text-sm">
                {customer.orders.map((order) => (
                  <li key={order.id} className="list-row"><Link href={`/orders/${order.id}`}>{order.order_number} · {order.status} · {formatINR(order.total_paise)}</Link></li>
                ))}
              </ul>
            </section>
            <section className="card p-4">
              <h2 className="font-semibold">Payment history</h2>
              <ul className="mt-3 text-sm">
                {customer.payments.map((payment) => (
                  <li key={payment.id} className="list-row">{payment.paid_at} · {formatINR(payment.amount_paise)} · {payment.method}</li>
                ))}
              </ul>
            </section>
          </div>
        </>
      )}
    </AppShell>
  );
}
