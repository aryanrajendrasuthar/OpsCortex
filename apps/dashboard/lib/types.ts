export interface Service {
  id: string;
  name: string;
  created_at: string;
}

export interface ContractVersion {
  id: string;
  version_number: number;
  json_schema: Record<string, unknown>;
  sample_count: number;
  is_baseline: boolean;
  inferred_at: string;
}

export interface Contract {
  id: string;
  service_id: string;
  path_template: string;
  http_method: string;
  status_code_class: string;
  current_version: ContractVersion | null;
}

export interface Consumer {
  service_id: string;
  service_name: string;
  auto_discovered: boolean;
  last_seen_at: string;
}

export interface Violation {
  id: string;
  contract_id: string;
  severity: "breaking" | "additive";
  field_path: string;
  description: string;
  llm_explanation: string | null;
  status: "open" | "resolved" | "ignored";
  created_at: string;
}
