"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";

import * as api from "@/lib/api";
import { useRequireAuth } from "@/lib/auth-context";
import type { Contract, ContractVersion } from "@/lib/types";

export default function ContractDetailPage() {
  const { accessToken } = useRequireAuth();
  const params = useParams<{ id: string }>();
  const [contract, setContract] = useState<Contract | null>(null);
  const [versions, setVersions] = useState<ContractVersion[]>([]);
  const [selected, setSelected] = useState<ContractVersion | null>(null);

  useEffect(() => {
    if (!accessToken) return;
    api.getContract(accessToken, params.id).then(setContract);
    api.getContractVersions(accessToken, params.id).then((v) => {
      setVersions(v);
      setSelected(v[v.length - 1] ?? null);
    });
  }, [accessToken, params.id]);

  if (!contract) return <p className="text-slate-500">Loading...</p>;

  return (
    <div>
      <h1 className="mb-1 text-xl font-semibold">
        {contract.http_method} {contract.path_template}
      </h1>
      <p className="mb-4 text-sm text-slate-500">Status class: {contract.status_code_class}</p>

      <div className="flex gap-6">
        <div className="w-40 shrink-0">
          <h2 className="mb-2 text-sm font-medium text-slate-500">Versions</h2>
          <ul className="flex flex-col gap-1">
            {versions.map((v) => (
              <li key={v.id}>
                <button
                  className={`w-full rounded px-2 py-1 text-left text-sm ${
                    selected?.id === v.id ? "bg-slate-900 text-white" : "hover:bg-slate-100"
                  }`}
                  onClick={() => setSelected(v)}
                >
                  v{v.version_number} {v.is_baseline && "(baseline)"}
                </button>
              </li>
            ))}
          </ul>
        </div>

        {selected && (
          <div className="flex-1">
            <p className="mb-2 text-sm text-slate-500">
              Inferred at {new Date(selected.inferred_at).toLocaleString()} from{" "}
              {selected.sample_count} samples
            </p>
            <pre className="overflow-auto rounded bg-slate-950 p-4 text-xs text-slate-100">
              {JSON.stringify(selected.json_schema, null, 2)}
            </pre>
          </div>
        )}
      </div>
    </div>
  );
}
