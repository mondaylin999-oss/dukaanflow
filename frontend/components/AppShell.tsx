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
    return <div className="p-8 text-sm text-[var(--muted)]">Loading shop workspace...</div>;
  }

  return (
    <div className="min-h-screen lg:grid lg:grid-cols-[240px_1fr]">
      <aside className="border-b border-[var(--line)] bg-[#fffdf9] lg:border-b-0 lg:border-r">
        <div className="flex items-center justify-between px-5 py-4">
          <Link href="/dashboard" className="text-lg font-bold text-[var(--brand)]">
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
        <p className="px-5 pb-3 text-xs text-[var(--muted)]">{user.business_name}</p>
        <nav className="flex gap-2 overflow-x-auto px-3 pb-3 lg:flex-col">
          {links.map((link) => {
            const Icon = link.icon;
            const active = pathname === link.href || pathname.startsWith(`${link.href}/`);
            return (
              <Link
                key={link.href}
                href={link.href}
                className={`flex items-center gap-2 rounded-xl px-3 py-2 text-sm font-medium ${
                  active ? "bg-[#e7f3f2] text-[var(--brand-dark)]" : "text-[var(--muted)] hover:bg-[#f3efe8]"
                }`}
              >
                <Icon size={16} />
                {t(lang, link.key)}
              </Link>
            );
          })}
        </nav>
        <button
          className="mx-3 mb-4 hidden items-center gap-2 rounded-xl px-3 py-2 text-sm text-[var(--muted)] lg:flex"
          onClick={() => {
            logout();
            router.push("/login");
          }}
        >
          <LogOut size={16} />
          {t(lang, "logout")}
        </button>
      </aside>
      <main className="p-4 md:p-8">{children}</main>
    </div>
  );
}
