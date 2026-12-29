"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
import { useAuth } from "@/hooks/useAuth";
import { errorMessage } from "@/lib/api";

export default function RegisterPage() {
  const { register } = useAuth();
  const router = useRouter();
  const [form, setForm] = useState({ full_name: "", business_name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      await register(form);
      router.push("/dashboard");
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto flex min-h-screen max-w-md items-center px-4">
      <form onSubmit={onSubmit} className="card w-full p-6">
        <h1 className="text-2xl font-bold">Create your shop account</h1>
        {(["full_name", "business_name", "email", "password"] as const).map((field) => (
          <div key={field} className="mt-4">
            <label className="block text-sm font-medium capitalize">{field.replace("_", " ")}</label>
            <input
              className="input mt-1"
              type={field === "password" ? "password" : field === "email" ? "email" : "text"}
              value={form[field]}
              onChange={(e) => setForm({ ...form, [field]: e.target.value })}
              required
              minLength={field === "password" ? 8 : 2}
            />
          </div>
        ))}
        {error ? <p className="mt-3 text-sm text-[var(--danger)]">{error}</p> : null}
        <button className="btn btn-primary mt-5 w-full" disabled={loading}>{loading ? "Creating..." : "Create account"}</button>
        <p className="mt-4 text-sm text-[var(--muted)]">
          Already registered? <Link href="/login" className="font-semibold text-[var(--brand)]">Log in</Link>
        </p>
      </form>
    </div>
  );
}
