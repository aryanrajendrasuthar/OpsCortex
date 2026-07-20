"use client";

import { useEffect, useState } from "react";

import * as api from "@/lib/api";
import { useRequireAuth } from "@/lib/auth-context";
import type { Consumer, Service } from "@/lib/types";

export default function ServicesPage() {
  const { accessToken } = useRequireAuth();
  const [services, setServices] = useState<Service[]>([]);
  const [consumersByService, setConsumersByService] = useState<Record<string, Consumer[]>>({});
  const [expanded, setExpanded] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!accessToken) return;
    api
      .listServices(accessToken)
      .then(setServices)
      .finally(() => setLoading(false));
  }, [accessToken]);

  async function toggleConsumers(serviceId: string) {
    if (expanded === serviceId) {
      setExpanded(null);
      return;
    }
    setExpanded(serviceId);
    if (!consumersByService[serviceId] && accessToken) {
      const consumers = await api.listConsumers(accessToken, serviceId);
      setConsumersByService((prev) => ({ ...prev, [serviceId]: consumers }));
    }
  }

  if (loading) return <p className="text-slate-500">Loading services...</p>;
  if (services.length === 0) {
    return (
      <p className="text-slate-500">
        No services discovered yet. Instrument a service with the ContractMesh SDK and send some
        traffic — see modules/contractmesh/docs/README.md.
      </p>
    );
  }

  return (
    <div>
      <h1 className="mb-4 text-xl font-semibold">Services</h1>
      <ul className="divide-y divide-slate-200 rounded border border-slate-200">
        {services.map((service) => (
          <li key={service.id} className="p-4">
            <button
              className="w-full text-left font-medium"
              onClick={() => toggleConsumers(service.id)}
            >
              {service.name}
            </button>
            {expanded === service.id && (
              <div className="mt-2 text-sm text-slate-600">
                {(consumersByService[service.id] ?? []).length === 0 ? (
                  <p>No consumers discovered yet.</p>
                ) : (
                  <ul className="list-disc pl-5">
                    {consumersByService[service.id].map((c) => (
                      <li key={c.service_id}>
                        {c.service_name}{" "}
                        <span className="text-xs text-slate-400">
                          ({c.auto_discovered ? "auto-discovered" : "manually added"})
                        </span>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}
