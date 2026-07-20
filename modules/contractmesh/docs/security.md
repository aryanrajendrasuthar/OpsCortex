# ContractMesh — security and data handling

See the repo-root [`SECURITY.md`](../../../SECURITY.md) for the platform-wide posture. This page covers what's specific to the data ContractMesh handles.

## What ContractMesh sees

Sampled request/response bodies from your instrumented services — by default 100% of traffic in the demo (`sample_rate=1.0`), and whatever rate you configure in production (typically 1-in-10 or lower).

## PII handling

A regex-based scrubber (email, phone, SSN, credit-card-shaped number patterns) runs **twice**: once client-side in the SDK before a sample ever leaves your service, and again server-side on receipt, as defense in depth. This is a safety net, not a guarantee — it will not catch every possible PII shape (e.g. free-text fields containing names). Avoid instrumenting endpoints whose bodies you know contain sensitive data you don't want ContractMesh to see at all; sampling is per-endpoint via the SDK's `sample_rate`.

## Encryption at rest

Scrubbed request/response bodies are further encrypted at the application layer (AES-256-GCM) before being written to PostgreSQL — see [ADR 0007](../../../docs/adr/0007-field-level-encryption-for-traffic-samples.md). The retention window (`CONTRACTMESH_SAMPLE_RETENTION_HOURS`, default 24h) limits how long raw (if scrubbing missed something) bodies exist at all; only the generalized *schema*, not raw payloads, persists beyond that window.

## Auth summary

Argon2id passwords, RS256 JWTs with rotation-and-reuse-detection on refresh, TOTP MFA for owner/admin, SHA-256-hashed API keys. See root `SECURITY.md` for the full list.
