"use client";

import { useEffect, useState } from "react";
import Link from "next/link";

import * as api from "@/lib/api";
import { useRequireAuth } from "@/lib/auth-context";
import type { Contract } from "@/lib/types";

export default function ContractsPage() {
  const { accessToken } = useRequireAuth();
  const [contracts, setContracts] = useState<Contract[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!accessToken) return;
    api
      .listContracts(accessToken)
      .then(setContracts)
      .finally(() => setLoading(false));
  }, [accessToken]);

  if (loading) return <p className="text-slate-500">Loading contracts...</p>;

  return (
    <div>
      <h1 className="mb-4 text-xl font-semibold">Contracts</h1>
      {contracts.length === 0 ? (
        <p className="text-slate-500">
          No contracts inferred yet — each endpoint needs at least the configured minimum sample
          count before a baseline is established.
        </p>
      ) : (
        <table className="w-full border-collapse text-sm">
          <thead>
            <tr className="border-b border-slate-200 text-left text-slate-500">
              <th className="py-2">Endpoint</th>
              <th className="py-2">Status</th>
              <th className="py-2">Version</th>
              <th className="py-2">Samples</th>
            </tr>
          </thead>
          <tbody>
            {contracts.map((c) => (
              <tr key={c.id} className="border-b border-slate-100">
                <td className="py-2">
                  <Link href={`/contracts/${c.id}`} className="text-blue-700 hover:underline">
                    {c.http_method} {c.path_template}
                  </Link>
                </td>
                <td className="py-2">{c.status_code_class}</td>
                <td className="py-2">
                  {c.current_version
                    ? `v${c.current_version.version_number}${c.current_version.is_baseline ? " (baseline)" : ""}`
                    : "pending baseline"}
                </td>
                <td className="py-2">{c.current_version?.sample_count ?? "-"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
