# 7. Application-level field encryption for traffic sample bodies

## Status
Accepted

## Context
`OpsCortex_Master_Project_Plan.md` §13.3 requires encryption at rest for sensitive fields. `TrafficSample.request_body`/`response_body` are the most sensitive columns in ContractMesh's schema: they hold sampled real request/response payloads (after PII scrubbing, but scrubbing is a regex-based safety net, not a guarantee — see `modules/contractmesh/docs/security.md`).

## Decision
`request_body` and `response_body` are encrypted at the application layer with AES-256-GCM (via the `cryptography` package) before being written to PostgreSQL, keyed from `CONTRACTMESH_FIELD_ENCRYPTION_KEY` (a 32-byte key provided via environment/secret store). This is in addition to, not instead of, the PII scrubber that runs before persistence.

For the MVP, the key is a single static value with no rotation and no external KMS integration (AWS Secrets Manager / KMS envelope encryption is the plan's §13.3 long-term design).

## Consequences
- Raw traffic bodies are not readable directly from a database dump or backup without the encryption key, even though hashing (used for passwords/API keys) is not applicable here since the plaintext must be recoverable for inference.
- **Deferred, tracked here rather than silently dropped:** key rotation and KMS-backed envelope encryption. Rotating `CONTRACTMESH_FIELD_ENCRYPTION_KEY` today requires re-encrypting existing rows out-of-band; this is acceptable for an MVP with no production customer data yet, and should be revisited before any real customer traffic is ingested.
