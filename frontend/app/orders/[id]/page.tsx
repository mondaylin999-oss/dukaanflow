"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { PageHeader } from "@/components/PageHeader";
import { api, errorMessage, formatINR } from "@/lib/api";
import { formatStatus, useRecordId } from "@/lib/recordId";

type Order = {
  id: number;
  order_number: string;
  customer_name: string;
  status: string;
  payment_status: string;
  order_date: string;
  delivery_date: string | null;
  notes: string | null;
  total_paise: number;
  inventory_deducted: boolean;
  items: { id: number; product_name: string; quantity: string; unit: string; unit_price_paise: number; line_total_paise: number }[];
};

export default function OrderDetailPage() {
  const id = useRecordId();
  const [order, setOrder] = useState<Order | null>(null);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");

  async function load() {
    const data = await api<Order>(`/api/orders/${id}`);
    setOrder(data);
    setStatus(data.status);
  }

  useEffect(() => {
    if (!id) return;
    load().catch((err) => setError(errorMessage(err)));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  async function confirm() {
    setError("");
    try {
      await api(`/api/orders/${id}/confirm`, { method: "POST" });
      await load();
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  async function cancel() {
    if (!window.confirm("Cancel this order?")) return;
    await api(`/api/orders/${id}/cancel`, { method: "POST" });
    await load();
  }

  async function updateStatus() {
    await api(`/api/orders/${id}`, { method: "PATCH", body: JSON.stringify({ status }) });
    await load();
  }

  return (
    <AppShell>
      {!order ? <p>Loading order...</p> : (
        <>
          <PageHeader title={order.order_number} lead={`${order.customer_name} · ${formatStatus(order.status)} · ${formatStatus(order.payment_status)}`} />
          <div className="card mt-4 p-5">
            <div className="grid gap-2 text-sm md:grid-cols-2">
              <p>Order date: {order.order_date}</p>
              <p>Delivery date: {order.delivery_date || "Not set"}</p>
              <p>Inventory deducted: {order.inventory_deducted ? "Yes" : "No"}</p>
              <p>Notes: {order.notes || "None"}</p>
            </div>
            <div className="table-wrap">
              <table className="mt-4 w-full text-left text-sm">
                <thead><tr className="text-[var(--muted)]"><th className="py-2">Product</th><th>Qty</th><th>Price</th><th>Total</th></tr></thead>
                <tbody>
                  {order.items.map((item) => (
                    <tr key={item.id} className="border-t border-[var(--line)]">
                      <td className="py-2">{item.product_name}</td>
                      <td>{item.quantity} {item.unit}</td>
                      <td>{formatINR(item.unit_price_paise)}</td>
                      <td>{formatINR(item.line_total_paise)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="mt-4 text-xl font-bold">{formatINR(order.total_paise)}</p>
          </div>
          {error ? <p className="mt-3 text-sm text-[var(--danger)]">{error}</p> : null}
          <div className="mt-4 flex flex-wrap gap-2">
            {["draft", "pending_confirmation"].includes(order.status) ? <button className="btn btn-primary" onClick={confirm}>Confirm order</button> : null}
            {order.status !== "cancelled" && order.status !== "delivered" ? <button className="btn btn-danger" onClick={cancel}>Cancel order</button> : null}
            <select className="select w-auto" value={status} onChange={(e) => setStatus(e.target.value)}>
              {["processing", "ready_for_delivery", "delivered"].map((item) => <option key={item}>{item}</option>)}
            </select>
            <button className="btn btn-secondary" onClick={updateStatus}>Update status</button>
          </div>
        </>
      )}
    </AppShell>
  );
}
