# Architecture

This describes the system **as built**. For the long-term platform vision across all 7 modules, see `OpsCortex_Master_Project_Plan.md`. For the reasoning behind every place this document diverges from that plan, see `docs/adr/`.

## System overview

```
                    ┌─────────────────────┐
   instrumented  ──▶ │  ContractMesh API   │ ◀── dashboard (Next.js)
   services          │  (FastAPI)          │
   (SDK middleware)  │  auth · ingest ·    │
                      │  contracts ·        │
                      │  violations ·       │
                      │  validate           │ ◀── GitHub Action (CI gate)
                      └─────────┬────────────┘
                                │ writes TrafficSample rows
                                ▼
                      ┌─────────────────────┐
                      │     PostgreSQL       │◀────────┐
                      └─────────┬────────────┘         │
                                │ SKIP LOCKED claim      │ reads/writes
                                ▼                        │
                      ┌─────────────────────┐            │
                      │  Inference worker    │────────────┘
                      │  (separate process)  │
                      │  genson generalize →  │
                      │  classifier → optional│
                      │  Claude enrichment    │
                      └─────────────────────┘

                      Redis: rate limiting only
```

## Why one FastAPI monolith instead of four services + a Java registry

The master plan's §6.2 specifies `traffic-tap`, `schema-inferrer`, `contract-registry` (Java/Spring Boot), and `deploy-validator` as four separate services. At this scale, none of "ingest," "look up a contract," and "validate a deploy" benefit from process or language isolation — they share the same data model and the same trust boundary. They are FastAPI routers in one `api` process. The **one** boundary that does matter is inference, which is CPU-bound and asynchronous relative to the request/response cycle — that's a separate `worker` process. See ADR 0002.

## Data flow: from a raw request to a blocked deploy

1. A service adds the `opcortex-contractmesh` SDK middleware. It samples 1-in-N requests, captures the **matched route template** (not a regex-guessed URL — see ADR 0006), scrubs obvious PII client-side, and POSTs the sample to `/api/v1/ingest`.
2. The API scrubs PII server-side as well (defense in depth), encrypts the body (AES-256-GCM, ADR 0007), and inserts a `TrafficSample` row with `status='pending'`.
3. A Postgres trigger fires `pg_notify`; the worker (or its periodic poll fallback) claims a batch of same-endpoint samples with `SELECT ... FOR UPDATE SKIP LOCKED` (ADR 0004).
4. The worker decrypts, generalizes the batch into a JSON Schema with `genson`, and — only once `CONTRACTMESH_MIN_SAMPLES_FOR_INFERENCE` samples exist in the window — compares its hash against the current `ApiContractVersion`. If unchanged, nothing new is written. If changed, a new version is persisted.
5. The classifier (deterministic rules — ADR 0003) diffs the new version against the previous one and records a `Violation` for every breaking or additive change, one row per affected consumer.
6. If a caller sent `X-OpsCortex-Service` on a request that reached this endpoint, that service is auto-registered as a `ContractConsumer` (ADR 0006) — this is what makes "which service breaks" a real answer instead of a fixture.
7. CI calls `POST /api/v1/validate` with a service name and version. The API returns the latest classification result for every registered consumer of that service's contracts. The GitHub Action fails the build on any `breaking` violation unless `fail-on-breaking: false` was set — and even then, the violation and the override are recorded in `AuditLog` (nothing is silently swallowed).

## Security model (see `SECURITY.md` for the full list)

- Every query is scoped by `org_id` taken from the authenticated JWT or API key — never from client-supplied parameters (IDOR defense).
- Passwords: Argon2id. Machine auth: `ocm_live_<random>` API keys, SHA-256 hashed at rest. JWTs: RS256 via PyJWT with `algorithms=["RS256"]` pinned at verification (ADR 0005).
- Refresh tokens rotate on every use; replay of a revoked token revokes its whole family (ADR 0005).
- TOTP MFA enforced for `owner`/`admin`.
- Rate limiting (slowapi + Redis) keyed by identity, not just IP; a tighter login-specific brute-force backoff.
- `TrafficSample` bodies are encrypted at rest at the application layer (ADR 0007), in addition to PII scrubbing before persistence.

## Deliberate simplifications and their upgrade paths

| Plan's design | What's built instead | Upgrade trigger |
|---|---|---|
| Kafka topics | Postgres outbox + `LISTEN/NOTIFY` | Ingestion volume exceeds single-worker throughput, or a second consumer needs the same stream |
| Neo4j shared graph | Relational FKs (`ApiContract`, `ContractConsumer`) | A second module needs to query the same cross-module graph |
| Elasticsearch | PostgreSQL indexed columns | Full-text/semantic search becomes a real requirement (SpecMind is the likely first candidate — see its stub README) |
| Java/Spring Boot registry | FastAPI router in the same process | Never, at this scale — see ADR 0002 |
| LLM-only schema inference | Deterministic `genson` generalization + optional Claude enrichment | Not planned — this is a permanent correctness decision, not a stopgap (ADR 0003) |
