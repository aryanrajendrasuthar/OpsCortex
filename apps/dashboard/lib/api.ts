import type { Consumer, Contract, ContractVersion, Service, Violation } from "./types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

async function request<T>(
  path: string,
  accessToken: string | null,
  init: RequestInit = {},
): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set("Content-Type", "application/json");
  if (accessToken) headers.set("Authorization", `Bearer ${accessToken}`);

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers,
    credentials: "include",
  });

  if (!response.ok) {
    const body = await response.text();
    throw new ApiError(response.status, body || response.statusText);
  }
  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}

export async function login(email: string, password: string, totpCode?: string) {
  return request<{ access_token: string; mfa_required: boolean }>("/api/v1/auth/login", null, {
    method: "POST",
    body: JSON.stringify({ email, password, totp_code: totpCode }),
  });
}

export async function register(orgName: string, email: string, password: string) {
  return request<{ access_token: string }>("/api/v1/auth/register", null, {
    method: "POST",
    body: JSON.stringify({ org_name: orgName, email, password }),
  });
}

export async function refresh() {
  return request<{ access_token: string }>("/api/v1/auth/refresh", null, { method: "POST" });
}

export async function logout() {
  return request<void>("/api/v1/auth/logout", null, { method: "POST" });
}

export const listServices = (token: string) => request<Service[]>("/api/v1/services", token);

export const listConsumers = (token: string, serviceId: string) =>
  request<Consumer[]>(`/api/v1/services/${serviceId}/consumers`, token);

export const listContracts = (token: string) => request<Contract[]>("/api/v1/contracts", token);

export const getContract = (token: string, contractId: string) =>
  request<Contract>(`/api/v1/contracts/${contractId}`, token);

export const getContractVersions = (token: string, contractId: string) =>
  request<ContractVersion[]>(`/api/v1/contracts/${contractId}/versions`, token);

export const listViolations = (token: string) => request<Violation[]>("/api/v1/violations", token);

export const resolveViolation = (token: string, violationId: string, note?: string) =>
  request<Violation>(`/api/v1/violations/${violationId}/resolve`, token, {
    method: "POST",
    body: JSON.stringify({ resolution_note: note }),
  });
