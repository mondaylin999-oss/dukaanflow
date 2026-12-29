"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { DemoBanner } from "@/components/DemoBanner";
import { PageHeader } from "@/components/PageHeader";
import { api, errorMessage, formatINR } from "@/lib/api";

type Insights = {
  today_sales_paise: number;
  frequent_products: { name: string; quantity: string }[];
  low_stock: { name: string; stock_quantity: string; unit: string }[];
  outstanding_customers: { customer_name: string; outstanding_paise: number }[];
  pending_deliveries: { order_number: string; customer_name: string }[];
  unusual_order_volume: boolean;
  week_confirmed_orders: number;
  explanation: string;
  explanation_mode: string;
};

export default function InsightsPage() {
  const [data, setData] = useState<Insights | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api<Insights>("/api/insights/summary").then(setData).catch((err) => setError(errorMessage(err)));
  }, []);

  return (
    <AppShell>
      <PageHeader title="Business insights" lead="Numbers come from the database. AI only explains those calculated figures." />
      <div className="mt-4"><DemoBanner /></div>
      {error ? <p className="mt-3 text-sm text-[var(--danger)]">{error}</p> : null}
      {!data ? <p className="mt-4 text-sm text-[var(--muted)]">Loading insights...</p> : (
        <div className="mt-4 grid gap-4 lg:grid-cols-2">
          <div className="card metric-card p-4 pl-5"><p className="text-sm text-[var(--muted)]">Today&apos;s sales</p><p className="text-2xl font-bold">{formatINR(data.today_sales_paise)}</p></div>
          <div className="card metric-card p-4 pl-5"><p className="text-sm text-[var(--muted)]">Confirmed orders this week</p><p className="text-2xl font-bold">{data.week_confirmed_orders}</p></div>
          <div className="card p-4 lg:col-span-2">
            <p className="text-sm font-semibold">{data.explanation_mode === "live" ? "Live AI explanation" : "Demo explanation of calculated numbers"}</p>
            <p className="mt-2 leading-relaxed">{data.explanation}</p>
          </div>
          <div className="card p-4">
            <h2 className="font-semibold">Frequently ordered products</h2>
            <ul className="mt-2 text-sm">{data.frequent_products.map((item) => <li key={item.name} className="list-row">{item.name}: {item.quantity}</li>)}</ul>
          </div>
          <div className="card p-4">
            <h2 className="font-semibold">Low stock</h2>
            <ul className="mt-2 text-sm">{data.low_stock.map((item) => <li key={item.name} className="list-row">{item.name}: {item.stock_quantity} {item.unit}</li>)}</ul>
          </div>
          <div className="card p-4">
            <h2 className="font-semibold">Outstanding customers</h2>
            <ul className="mt-2 text-sm">{data.outstanding_customers.filter((item) => item.outstanding_paise > 0).map((item) => <li key={item.customer_name} className="list-row">{item.customer_name}: {formatINR(item.outstanding_paise)}</li>)}</ul>
          </div>
          <div className="card p-4">
            <h2 className="font-semibold">Pending deliveries</h2>
            <ul className="mt-2 text-sm">{data.pending_deliveries.map((item) => <li key={item.order_number} className="list-row">{item.order_number} · {item.customer_name}</li>)}</ul>
          </div>
        </div>
      )}
    </AppShell>
  );
}
