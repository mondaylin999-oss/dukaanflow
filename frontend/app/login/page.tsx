"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
import { useAuth } from "@/hooks/useAuth";
import { errorMessage } from "@/lib/api";

export default function LoginPage() {
  const { login } = useAuth();
  const router = useRouter();
  const [email, setEmail] = useState("owner@rajgrocery.demo");
  const [password, setPassword] = useState("DukaanFlow123!");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      await login(email, password);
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
        <h1 className="text-2xl font-bold">Log in to DukaanFlow</h1>
        <p className="mt-2 text-sm text-[var(--muted)]">Use the demo shop or your own account.</p>
        <label className="mt-5 block text-sm font-medium">Email</label>
        <input className="input mt-1" value={email} onChange={(e) => setEmail(e.target.value)} type="email" required />
        <label className="mt-4 block text-sm font-medium">Password</label>
        <input className="input mt-1" value={password} onChange={(e) => setPassword(e.target.value)} type="password" required />
        {error ? <p className="mt-3 text-sm text-[var(--danger)]">{error}</p> : null}
        <button className="btn btn-primary mt-5 w-full" disabled={loading}>{loading ? "Signing in..." : "Log in"}</button>
        <p className="mt-4 text-sm text-[var(--muted)]">
          New shop? <Link href="/register" className="font-semibold text-[var(--brand)]">Create an account</Link>
        </p>
      </form>
    </div>
  );
}
