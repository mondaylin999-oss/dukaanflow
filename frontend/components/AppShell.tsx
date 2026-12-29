"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Bell,
  Boxes,
  CreditCard,
  LayoutDashboard,
  Lightbulb,
  LogOut,
  MessageSquare,
  Settings,
  ShoppingBag,
  Users,
} from "lucide-react";
import { useEffect } from "react";
import { useAuth } from "@/hooks/useAuth";
import { t } from "@/lib/i18n";

const links = [
  { href: "/dashboard", key: "dashboard", icon: LayoutDashboard },
  { href: "/assistant", key: "assistant", icon: MessageSquare },
  { href: "/orders", key: "orders", icon: ShoppingBag },
  { href: "/inventory", key: "inventory", icon: Boxes },
  { href: "/customers", key: "customers", icon: Users },
  { href: "/payments", key: "payments", icon: CreditCard },
  { href: "/reminders", key: "reminders", icon: Bell },
  { href: "/insights", key: "insights", icon: Lightbulb },
  { href: "/settings", key: "settings", icon: Settings },
] as const;

export function AppShell({ children }: { children: React.ReactNode }) {
  const { user, loading, logout, lang, setLang } = useAuth();
  const pathname = usePathname();
  const router = useRouter();

  useEffect(() => {
    if (!loading && !user) router.replace("/login");
  }, [loading, user, router]);

  if (loading || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center p-8">
        <div className="card px-6 py-5 text-sm text-[var(--muted)]">Loading shop workspace...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen lg:grid lg:grid-cols-[260px_1fr]">
      <aside className="bg-[var(--sidebar)] text-white lg:min-h-screen">
        <div className="flex items-center justify-between gap-3 px-5 py-5">
          <Link href="/dashboard" className="display text-xl font-semibold tracking-tight">
            DukaanFlow
          </Link>
          <select
            className="select w-auto py-1 text-sm"
            value={lang}
            onChange={(event) => setLang(event.target.value === "hi" ? "hi" : "en")}
            aria-label="Language"
          >
            <option value="en">English</option>
            <option value="hi">हिन्दी</option>
          </select>
        </div>
        <div className="mx-5 mb-4 rounded-2xl bg-white/8 px-3 py-3">
          <p className="text-xs uppercase tracking-[0.16em] text-[var(--sidebar-muted)]">Shop</p>
          <p className="mt-1 text-sm font-semibold">{user.business_name}</p>
        </div>
        <nav className="flex gap-2 overflow-x-auto px-3 pb-3 lg:flex-col">
          {links.map((link) => {
            const Icon = link.icon;
            const active = pathname === link.href || pathname.startsWith(`${link.href}/`);
            return (
              <Link
                key={link.href}
                href={link.href}
                className={`flex shrink-0 items-center gap-2 rounded-2xl px-3 py-2.5 text-sm font-medium ${
                  active ? "bg-[var(--accent)] text-white" : "text-[var(--sidebar-muted)] hover:bg-white/8 hover:text-white"
                }`}
              >
                <Icon size={16} />
                {t(lang, link.key)}
              </Link>
            );
          })}
        </nav>
        <button
          className="mx-3 mb-5 mt-2 flex items-center gap-2 rounded-2xl px-3 py-2 text-sm text-[var(--sidebar-muted)] hover:bg-white/8 hover:text-white"
          onClick={() => {
            logout();
            router.push("/login");
          }}
        >
          <LogOut size={16} />
          {t(lang, "logout")}
        </button>
      </aside>
      <main className="p-4 pb-20 md:p-8">{children}</main>
    </div>
  );
}
