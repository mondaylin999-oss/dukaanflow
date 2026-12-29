"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { DemoBanner } from "@/components/DemoBanner";
import { EmptyState } from "@/components/EmptyState";
import { PageHeader } from "@/components/PageHeader";
import { api, errorMessage, formatINR } from "@/lib/api";
import { t } from "@/lib/i18n";
import { useAuth } from "@/hooks/useAuth";

type Summary = {
  today_sales_paise: number;
  today_orders: number;
  pending_orders: number;
  low_stock_count: number;
  outstanding_paise: number;
  low_stock_products: { id: number; name: string; stock_quantity: string; unit: string }[];
  outstanding_customers: { customer_id: number; customer_name: string; outstanding_paise: number }[];
  recent_orders: { id: number; order_number: string; customer_name: string; status: string; total_paise: number }[];
  recent_payments: { id: number; customer_name: string; amount_paise: number; method: string }[];
  upcoming_deliveries: { id: number; order_number: string; customer_name: string; delivery_date: string }[];
  ai_summary: string;
  ai_summary_mode: string;
};

export default function DashboardPage() {
  const { lang } = useAuth();
  const [data, setData] = useState<Summary | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api<Summary>("/api/dashboard/summary").then(setData).catch((err) => setError(errorMessage(err)));
  }, []);

  return (
    <AppShell>
      <PageHeader
        title={t(lang, "dashboard")}
        lead="Today's shop picture, calculated from saved records."
        action={<Link href="/assistant" className="btn btn-accent">Open assistant</Link>}
      />
      <div className="mt-4"><DemoBanner /></div>
      {error ? <p className="mt-4 text-[var(--danger)]">{error}</p> : null}
      {!data && !error ? <p className="mt-6 text-sm text-[var(--muted)]">Loading dashboard...</p> : null}
      {data ? (
        <>
          <div className="mt-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-5">
            {[
              [t(lang, "todaySales"), formatINR(data.today_sales_paise)],
              [t(lang, "todayOrders"), String(data.today_orders)],
              [t(lang, "pendingOrders"), String(data.pending_orders)],
              [t(lang, "lowStock"), String(data.low_stock_count)],
              [t(lang, "outstanding"), formatINR(data.outstanding_paise)],
            ].map(([label, value]) => (
              <div key={label} className="card metric-card p-4 pl-5">
                <p className="text-sm text-[var(--muted)]">{label}</p>
                <p className="mt-2 text-2xl font-bold">{value}</p>
              </div>
            ))}
          </div>
          <div className="card mt-6 p-5">
            <p className="text-sm font-semibold">Daily summary · {data.ai_summary_mode === "live" ? "Live AI explanation" : "Demo explanation of calculated numbers"}</p>
            <p className="mt-2 leading-relaxed">{data.ai_summary}</p>
          </div>
          <div className="mt-6 grid gap-4 lg:grid-cols-2">
            <section className="card p-5">
              <h2 className="text-lg font-semibold">Recent orders</h2>
              {data.recent_orders.length === 0 ? <EmptyState title="No orders yet" body="Create the first order from the assistant or Orders page." /> : (
                <ul className="mt-3 text-sm">
                  {data.recent_orders.map((order) => (
                    <li key={order.id} className="list-row">
                      <Link href={`/orders/${order.id}`} className="font-medium text-[var(--brand)]">{order.order_number} · {order.customer_name}</Link>
                      <span>{formatINR(order.total_paise)} · {order.status.replaceAll("_", " ")}</span>
                    </li>
                  ))}
                </ul>
              )}
            </section>
            <section className="card p-5">
              <h2 className="text-lg font-semibold">Upcoming deliveries</h2>
              {data.upcoming_deliveries.length === 0 ? <p className="mt-3 text-sm text-[var(--muted)]">No upcoming deliveries.</p> : (
                <ul className="mt-3 text-sm">
                  {data.upcoming_deliveries.map((order) => (
                    <li key={order.id} className="list-row">{order.delivery_date} · {order.order_number} · {order.customer_name}</li>
                  ))}
                </ul>
              )}
            </section>
            <section className="card p-5">
              <h2 className="text-lg font-semibold">Low stock</h2>
              {data.low_stock_products.length === 0 ? <p className="mt-3 text-sm text-[var(--muted)]">All products are above minimum stock.</p> : (
                <ul className="mt-3 text-sm">
                  {data.low_stock_products.map((product) => (
                    <li key={product.id} className="list-row"><Link href={`/inventory/${product.id}`}>{product.name}: {product.stock_quantity} {product.unit}</Link></li>
                  ))}
                </ul>
              )}
            </section>
            <section className="card p-5">
              <h2 className="text-lg font-semibold">Recent payments</h2>
              {data.recent_payments.length === 0 ? <p className="mt-3 text-sm text-[var(--muted)]">No payments recorded yet.</p> : (
                <ul className="mt-3 text-sm">
                  {data.recent_payments.map((payment) => (
                    <li key={payment.id} className="list-row">{payment.customer_name} · {formatINR(payment.amount_paise)} · {payment.method}</li>
                  ))}
                </ul>
              )}
            </section>
          </div>
        </>
      ) : null}
    </AppShell>
  );
}
