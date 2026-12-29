"use client";

import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { EmptyState } from "@/components/EmptyState";
import { PageHeader } from "@/components/PageHeader";
import { api, errorMessage, formatINR } from "@/lib/api";

type Product = {
  id: number;
  name: string;
  unit: string;
  stock_quantity: string;
  min_stock: string;
  selling_price_paise: number;
  low_stock: boolean;
};

export default function InventoryPage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [error, setError] = useState("");
  const [form, setForm] = useState({ name: "", unit: "kg", stock_quantity: "0", min_stock: "0", purchase_price: "0", selling_price: "0" });

  async function load() {
    setProducts(await api<Product[]>("/api/products"));
  }

  useEffect(() => {
    load().catch((err) => setError(errorMessage(err)));
  }, []);

  async function createProduct(event: FormEvent) {
    event.preventDefault();
    try {
      await api("/api/products", { method: "POST", body: JSON.stringify(form) });
      setForm({ name: "", unit: "kg", stock_quantity: "0", min_stock: "0", purchase_price: "0", selling_price: "0" });
      await load();
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  return (
    <AppShell>
      <PageHeader title="Inventory" lead="Track stock, prices, and low-stock products." />
      <form onSubmit={createProduct} className="card mt-4 grid gap-3 p-4 md:grid-cols-3">
        <input className="input" placeholder="Product name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
        <input className="input" placeholder="Unit" value={form.unit} onChange={(e) => setForm({ ...form, unit: e.target.value })} required />
        <input className="input" aria-label="Stock" placeholder="Stock" value={form.stock_quantity} onChange={(e) => setForm({ ...form, stock_quantity: e.target.value })} />
        <input className="input" aria-label="Minimum stock" placeholder="Minimum stock" value={form.min_stock} onChange={(e) => setForm({ ...form, min_stock: e.target.value })} />
        <input className="input" aria-label="Purchase price" placeholder="Purchase price" value={form.purchase_price} onChange={(e) => setForm({ ...form, purchase_price: e.target.value })} />
        <input className="input" aria-label="Selling price" placeholder="Selling price" value={form.selling_price} onChange={(e) => setForm({ ...form, selling_price: e.target.value })} />
        <button className="btn btn-primary md:col-span-3">Add product</button>
      </form>
      {error ? <p className="mt-3 text-sm text-[var(--danger)]">{error}</p> : null}
      <div className="mt-4 grid gap-3 md:grid-cols-2">
        {products.length === 0 ? <EmptyState title="No products" body="Add the first product to start tracking stock." /> : products.map((product) => (
          <Link key={product.id} href={`/inventory/${product.id}`} className="card p-4 transition hover:-translate-y-0.5">
            <div className="flex items-center justify-between gap-3">
              <h2 className="font-semibold">{product.name}</h2>
              {product.low_stock ? <span className="badge badge-warn">Low stock</span> : <span className="badge">In stock</span>}
            </div>
            <p className="mt-2 text-sm text-[var(--muted)]">{product.stock_quantity} {product.unit} · min {product.min_stock} · {formatINR(product.selling_price_paise)}</p>
          </Link>
        ))}
      </div>
    </AppShell>
  );
}
