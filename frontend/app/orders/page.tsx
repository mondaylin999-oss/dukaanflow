"use client";

import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { EmptyState } from "@/components/EmptyState";
import { PageHeader } from "@/components/PageHeader";
import { api, errorMessage, formatINR } from "@/lib/api";

type Order = { id: number; order_number: string; customer_name: string; status: string; payment_status: string; total_paise: number; delivery_date: string | null };
type Customer = { id: number; name: string };
type Product = { id: number; name: string; unit: string };

export default function OrdersPage() {
  const [orders, setOrders] = useState<Order[]>([]);
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [status, setStatus] = useState("");
  const [customerId, setCustomerId] = useState("");
  const [error, setError] = useState("");
  const [form, setForm] = useState({ customer_id: "", product_id: "", quantity: "1", delivery_date: "" });

  async function load() {
    const params = new URLSearchParams();
    if (status) params.set("status", status);
    if (customerId) params.set("customer_id", customerId);
    const [orderRows, customerRows, productRows] = await Promise.all([
      api<Order[]>(`/api/orders?${params.toString()}`),
      api<Customer[]>("/api/customers"),
      api<Product[]>("/api/products"),
    ]);
    setOrders(orderRows);
    setCustomers(customerRows);
    setProducts(productRows);
  }

  useEffect(() => {
    load().catch((err) => setError(errorMessage(err)));
    // Reload when filters change.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [status, customerId]);

  async function createOrder(event: FormEvent) {
    event.preventDefault();
    setError("");
    try {
      await api("/api/orders", {
        method: "POST",
        body: JSON.stringify({
          customer_id: Number(form.customer_id),
          delivery_date: form.delivery_date || null,
          items: [{ product_id: Number(form.product_id), quantity: form.quantity }],
        }),
      });
      await load();
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  return (
    <AppShell>
      <PageHeader title="Orders" lead="Filter, create, and open shop orders." />
      <div className="mt-4 flex flex-wrap gap-3">
        <select className="select w-auto" value={status} onChange={(e) => setStatus(e.target.value)}>
          <option value="">All statuses</option>
          {["draft", "pending_confirmation", "confirmed", "processing", "ready_for_delivery", "delivered", "cancelled"].map((item) => (
            <option key={item} value={item}>{item}</option>
          ))}
        </select>
        <select className="select w-auto" value={customerId} onChange={(e) => setCustomerId(e.target.value)}>
          <option value="">All customers</option>
          {customers.map((customer) => <option key={customer.id} value={customer.id}>{customer.name}</option>)}
        </select>
      </div>
      <form onSubmit={createOrder} className="card mt-4 grid gap-3 p-4 md:grid-cols-5">
        <select className="select" value={form.customer_id} onChange={(e) => setForm({ ...form, customer_id: e.target.value })} required>
          <option value="">Customer</option>
          {customers.map((customer) => <option key={customer.id} value={customer.id}>{customer.name}</option>)}
        </select>
        <select className="select" value={form.product_id} onChange={(e) => setForm({ ...form, product_id: e.target.value })} required>
          <option value="">Product</option>
          {products.map((product) => <option key={product.id} value={product.id}>{product.name}</option>)}
        </select>
        <input className="input" aria-label="Quantity" placeholder="Quantity" value={form.quantity} onChange={(e) => setForm({ ...form, quantity: e.target.value })} />
        <input className="input" aria-label="Delivery date" type="date" value={form.delivery_date} onChange={(e) => setForm({ ...form, delivery_date: e.target.value })} />
        <button className="btn btn-primary">Create order</button>
      </form>
      {error ? <p className="mt-3 text-sm text-[var(--danger)]">{error}</p> : null}
      <div className="mt-4 space-y-3">
        {orders.length === 0 ? <EmptyState title="No orders" body="Create an order here or speak it to the assistant." /> : orders.map((order) => (
          <Link key={order.id} href={`/orders/${order.id}`} className="card flex flex-wrap items-center justify-between gap-3 p-4 transition hover:-translate-y-0.5">
            <div>
              <p className="font-semibold">{order.order_number} · {order.customer_name}</p>
              <p className="mt-1 text-sm text-[var(--muted)]">{order.status.replaceAll("_", " ")} · {order.payment_status.replaceAll("_", " ")} · delivery {order.delivery_date || "not set"}</p>
            </div>
            <p className="font-semibold">{formatINR(order.total_paise)}</p>
          </Link>
        ))}
      </div>
    </AppShell>
  );
}
