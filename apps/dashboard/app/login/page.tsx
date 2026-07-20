"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

import { ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

export default function LoginPage() {
  const { login, register } = useAuth();
  const router = useRouter();

  const [mode, setMode] = useState<"login" | "register">("login");
  const [orgName, setOrgName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [totpCode, setTotpCode] = useState("");
  const [mfaRequired, setMfaRequired] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      if (mode === "register") {
        await register(orgName, email, password);
      } else {
        const result = await login(email, password, mfaRequired ? totpCode : undefined);
        if (result.mfaRequired) {
          setMfaRequired(true);
          setSubmitting(false);
          return;
        }
      }
      router.push("/services");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Something went wrong");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="mx-auto mt-16 max-w-sm">
      <h1 className="mb-6 text-xl font-semibold">
        {mode === "login" ? "Log in" : "Create an organization"}
      </h1>
      <form onSubmit={handleSubmit} className="flex flex-col gap-3">
        {mode === "register" && (
          <input
            className="rounded border border-slate-300 px-3 py-2"
            placeholder="Organization name"
            value={orgName}
            onChange={(e) => setOrgName(e.target.value)}
            required
          />
        )}
        <input
          className="rounded border border-slate-300 px-3 py-2"
          type="email"
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />
        <input
          className="rounded border border-slate-300 px-3 py-2"
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          minLength={12}
          required
        />
        {mfaRequired && (
          <input
            className="rounded border border-slate-300 px-3 py-2"
            placeholder="6-digit MFA code"
            value={totpCode}
            onChange={(e) => setTotpCode(e.target.value)}
            maxLength={6}
            required
          />
        )}
        {error && <p className="text-sm text-red-600">{error}</p>}
        <button
          type="submit"
          disabled={submitting}
          className="rounded bg-slate-900 px-3 py-2 text-white disabled:opacity-50"
        >
          {mode === "login" ? "Log in" : "Create organization"}
        </button>
      </form>
      <button
        className="mt-4 text-sm text-slate-500 underline"
        onClick={() => {
          setMode(mode === "login" ? "register" : "login");
          setError(null);
          setMfaRequired(false);
        }}
      >
        {mode === "login" ? "Need an organization? Create one" : "Already have an account? Log in"}
      </button>
    </div>
  );
}
