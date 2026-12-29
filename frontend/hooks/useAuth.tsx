"use client";

import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { api, getToken, setToken } from "@/lib/api";
import { getStoredLang, Lang, setStoredLang } from "@/lib/i18n";

type User = {
  id: number;
  email: string;
  full_name: string;
  business_id: number;
  business_name: string;
  language: string;
};

type AuthContextValue = {
  user: User | null;
  loading: boolean;
  lang: Lang;
  setLang: (lang: Lang) => void;
  login: (email: string, password: string) => Promise<void>;
  register: (payload: { email: string; password: string; full_name: string; business_name: string }) => Promise<void>;
  logout: () => void;
  refresh: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [lang, setLangState] = useState<Lang>("en");

  const refresh = async () => {
    if (!getToken()) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const me = await api<User>("/api/auth/me");
      setUser(me);
      if (me.language === "hi" || me.language === "en") setLangState(me.language);
    } catch {
      setToken(null);
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    setLangState(getStoredLang());
    refresh();
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      loading,
      lang,
      setLang: (next) => {
        setStoredLang(next);
        setLangState(next);
      },
      login: async (email, password) => {
        const result = await api<{ access_token: string }>("/api/auth/login", {
          method: "POST",
          body: JSON.stringify({ email, password }),
        });
        setToken(result.access_token);
        await refresh();
      },
      register: async (payload) => {
        const result = await api<{ access_token: string }>("/api/auth/register", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        setToken(result.access_token);
        await refresh();
      },
      logout: () => {
        setToken(null);
        setUser(null);
      },
      refresh,
    }),
    [user, loading, lang],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
