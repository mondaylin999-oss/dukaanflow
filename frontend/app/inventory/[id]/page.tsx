"use client";

import { useParams } from "next/navigation";
import { FormEvent, useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { api, errorMessage, formatINR } from "@/lib/api";

type ProductDetail = {
  id: number;
  name: string;
  unit: string;
  stock_quantity: string;
  min_stock: string;
  purchase_price_paise: number;
  selling_price_paise: number;
  movements: { id: number; movement_type: string; quantity: string; stock_after: string; notes: string | null; created_at: string }[];
};

export default function ProductDetailPage() {
  const params = useParams<{ id: string }>();
  const [product, setProduct] = useState<ProductDetail | null>(null);
  const [error, setError] = useState("");
  const [adjust, setAdjust] = useState({ quantity: "1", operation: "stock_in", notes: "" });
  const [edit, setEdit] = useState({ min_stock: "", selling_price: "" });

  async function load() {
    const data = await api<ProductDetail>(`/api/products/${params.id}`);
    setProduct(data);
    setEdit({ min_stock: String(data.min_stock), selling_price: String(data.selling_price_paise / 100) });
  }

  useEffect(() => {
    load().catch((err) => setError(errorMessage(err)));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [params.id]);

  async function saveEdit(event: FormEvent) {
    event.preventDefault();
    await api(`/api/products/${params.id}`, {
      method: "PATCH",
      body: JSON.stringify({ min_stock: edit.min_stock, selling_price: edit.selling_price }),
    });
    await load();
  }

  async function saveAdjust(event: FormEvent) {
    event.preventDefault();
    try {
      await api("/api/inventory/adjustments", {
        method: "POST",
        body: JSON.stringify({ product_id: Number(params.id), ...adjust }),
      });
      await load();
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  async function archive() {
    if (!window.confirm("Archive this product?")) return;
    await api(`/api/products/${params.id}`, { method: "DELETE" });
    window.location.href = "/inventory";
  }

  return (
    <AppShell>
      {!product ? <p>Loading product...</p> : (
        <>
          <h1 className="text-3xl font-bold">{product.name}</h1>
          <p className="mt-1 text-[var(--muted)]">{product.stock_quantity} {product.unit} in stock · buy {formatINR(product.purchase_price_paise)} · sell {formatINR(product.selling_price_paise)}</p>
          {error ? <p className="mt-3 text-sm text-[var(--danger)]">{error}</p> : null}
          <form onSubmit={saveEdit} className="card mt-4 grid gap-3 p-4 md:grid-cols-3">
            <input className="input" value={edit.min_stock} onChange={(e) => setEdit({ ...edit, min_stock: e.target.value })} />
            <input className="input" value={edit.selling_price} onChange={(e) => setEdit({ ...edit, selling_price: e.target.value })} />
            <button className="btn btn-primary">Save product</button>
          </form>
          <form onSubmit={saveAdjust} className="card mt-4 grid gap-3 p-4 md:grid-cols-4">
            <select className="select" value={adjust.operation} onChange={(e) => setAdjust({ ...adjust, operation: e.target.value })}>
              <option value="stock_in">Stock in</option>
              <option value="stock_out">Stock out</option>
              <option value="adjustment">Adjustment</option>
            </select>
            <input className="input" value={adjust.quantity} onChange={(e) => setAdjust({ ...adjust, quantity: e.target.value })} />
            <input className="input" placeholder="Notes" value={adjust.notes} onChange={(e) => setAdjust({ ...adjust, notes: e.target.value })} />
            <button className="btn btn-secondary">Record movement</button>
          </form>
          <button className="btn btn-danger mt-4" onClick={archive}>Archive product</button>
          <div className="card mt-4 p-4">
            <h2 className="font-semibold">Inventory history</h2>
            <ul className="mt-3 space-y-2 text-sm">
              {product.movements.map((movement) => (
                <li key={movement.id}>{movement.created_at} · {movement.movement_type} · {movement.quantity} · after {movement.stock_after} · {movement.notes}</li>
              ))}
            </ul>
          </div>
        </>
      )}
    </AppShell>
  );
}
