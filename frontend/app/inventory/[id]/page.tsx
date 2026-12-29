"use client";

import { useRouter } from "next/navigation";
import { FormEvent, useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { PageHeader } from "@/components/PageHeader";
import { api, errorMessage, formatINR } from "@/lib/api";
import { useRecordId } from "@/lib/recordId";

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
  const id = useRecordId();
  const router = useRouter();
  const [product, setProduct] = useState<ProductDetail | null>(null);
  const [error, setError] = useState("");
  const [adjust, setAdjust] = useState({ quantity: "1", operation: "stock_in", notes: "" });
  const [edit, setEdit] = useState({ min_stock: "", selling_price: "" });

  async function load() {
    const data = await api<ProductDetail>(`/api/products/${id}`);
    setProduct(data);
    setEdit({ min_stock: String(data.min_stock), selling_price: String(data.selling_price_paise / 100) });
  }

  useEffect(() => {
    if (!id) return;
    load().catch((err) => setError(errorMessage(err)));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  async function saveEdit(event: FormEvent) {
    event.preventDefault();
    await api(`/api/products/${id}`, {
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
        body: JSON.stringify({ product_id: Number(id), ...adjust }),
      });
      await load();
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  async function archive() {
    if (!window.confirm("Archive this product?")) return;
    await api(`/api/products/${id}`, { method: "DELETE" });
    router.push("/inventory");
  }

  return (
    <AppShell>
      {!product ? <p>Loading product...</p> : (
        <>
          <PageHeader
            title={product.name}
            lead={`${product.stock_quantity} ${product.unit} in stock · buy ${formatINR(product.purchase_price_paise)} · sell ${formatINR(product.selling_price_paise)}`}
          />
          {error ? <p className="mt-3 text-sm text-[var(--danger)]">{error}</p> : null}
          <form onSubmit={saveEdit} className="card mt-4 grid gap-3 p-4 md:grid-cols-3">
            <label className="text-sm font-medium">Minimum stock
              <input className="input mt-1" value={edit.min_stock} onChange={(e) => setEdit({ ...edit, min_stock: e.target.value })} />
            </label>
            <label className="text-sm font-medium">Selling price
              <input className="input mt-1" value={edit.selling_price} onChange={(e) => setEdit({ ...edit, selling_price: e.target.value })} />
            </label>
            <button className="btn btn-primary self-end">Save product</button>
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
                <li key={movement.id} className="list-row">{movement.created_at} · {movement.movement_type} · {movement.quantity} · after {movement.stock_after} · {movement.notes}</li>
              ))}
            </ul>
          </div>
        </>
      )}
    </AppShell>
  );
}
