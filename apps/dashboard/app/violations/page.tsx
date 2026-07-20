"use client";

import { useCallback, useEffect, useState } from "react";

import * as api from "@/lib/api";
import { useRequireAuth } from "@/lib/auth-context";
import type { Violation } from "@/lib/types";

export default function ViolationsPage() {
  const { accessToken } = useRequireAuth();
  const [violations, setViolations] = useState<Violation[]>([]);
  const [loading, setLoading] = useState(true);

  const refresh = useCallback(() => {
    if (!accessToken) return;
    api
      .listViolations(accessToken)
      .then(setViolations)
      .finally(() => setLoading(false));
  }, [accessToken]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  async function handleResolve(id: string) {
    if (!accessToken) return;
    await api.resolveViolation(accessToken, id);
    refresh();
  }

  if (loading) return <p className="text-slate-500">Loading violations...</p>;

  return (
    <div>
      <h1 className="mb-4 text-xl font-semibold">Violations</h1>
      {violations.length === 0 ? (
        <p className="text-slate-500">No violations recorded.</p>
      ) : (
        <ul className="flex flex-col gap-3">
          {violations.map((v) => (
            <li
              key={v.id}
              className={`rounded border p-4 ${
                v.severity === "breaking" ? "border-red-300 bg-red-50" : "border-amber-200 bg-amber-50"
              }`}
            >
              <div className="flex items-start justify-between gap-4">
                <div>
                  <p className="text-sm font-semibold uppercase tracking-wide text-slate-500">
                    {v.severity}
                  </p>
                  <p className="font-medium">{v.field_path}</p>
                  <p className="text-sm text-slate-700">{v.description}</p>
                  {v.llm_explanation && (
                    <p className="mt-1 text-sm italic text-slate-500">{v.llm_explanation}</p>
                  )}
                  <p className="mt-1 text-xs text-slate-400">
                    {v.status} · {new Date(v.created_at).toLocaleString()}
                  </p>
                </div>
                {v.status === "open" && (
                  <button
                    className="shrink-0 rounded bg-slate-900 px-3 py-1 text-sm text-white"
                    onClick={() => handleResolve(v.id)}
                  >
                    Resolve
                  </button>
                )}
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
