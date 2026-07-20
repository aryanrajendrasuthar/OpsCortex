"use client";

import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import * as api from "./api";

interface AuthState {
  accessToken: string | null;
  ready: boolean;
  login: (email: string, password: string, totpCode?: string) => Promise<{ mfaRequired: boolean }>;
  register: (orgName: string, email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [accessToken, setAccessToken] = useState<string | null>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    // Silent refresh on load: the access token lives only in memory (never
    // localStorage, to keep it out of reach of an XSS payload), so a page
    // reload relies on the httpOnly refresh cookie to re-establish a session.
    api
      .refresh()
      .then((res) => setAccessToken(res.access_token))
      .catch(() => setAccessToken(null))
      .finally(() => setReady(true));
  }, []);

  const login = useCallback(async (email: string, password: string, totpCode?: string) => {
    const res = await api.login(email, password, totpCode);
    if (res.mfa_required) return { mfaRequired: true };
    setAccessToken(res.access_token);
    return { mfaRequired: false };
  }, []);

  const register = useCallback(async (orgName: string, email: string, password: string) => {
    const res = await api.register(orgName, email, password);
    setAccessToken(res.access_token);
  }, []);

  const logout = useCallback(async () => {
    await api.logout();
    setAccessToken(null);
  }, []);

  return (
    <AuthContext.Provider value={{ accessToken, ready, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthState {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}

/** Redirects to /login once the silent-refresh check completes with no session. */
export function useRequireAuth(): AuthState {
  const auth = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (auth.ready && !auth.accessToken) router.replace("/login");
  }, [auth.ready, auth.accessToken, router]);

  return auth;
}
