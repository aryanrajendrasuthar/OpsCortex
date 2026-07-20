# 2. Single-stack MVP: defer Kafka, Neo4j, Elasticsearch, and Java

## Status
Accepted

## Context
`OpsCortex_Master_Project_Plan.md` §4–§6 specifies Kafka for traffic ingestion, Neo4j + Elasticsearch for the shared intelligence graph, and a Java/Spring Boot contract registry alongside Python services. That stack is justified at platform scale (multiple modules, high traffic volume, cross-module graph queries) but is unwarranted complexity for a single module's first working implementation, and conflicts with the instruction to keep the codebase minimal and simple rather than unnecessarily complex.

## Decision
ContractMesh (Module 1) is built as a single Python/FastAPI monolith (`api` process) plus one separate `worker` process, backed by PostgreSQL and Redis only:

- **Kafka → PostgreSQL outbox pattern.** `TrafficSample` rows themselves are the queue (`status`, `attempts`, `claimed_at` columns), claimed with `SELECT ... FOR UPDATE SKIP LOCKED` and woken via `LISTEN/NOTIFY` with a poll fallback. See ADR 0004.
- **Neo4j → relational tables.** `ApiContract`, `ApiContractVersion`, and `ContractConsumer` model the graph edges (`EXPOSES`, `CONSUMES`) as ordinary foreign keys. This is sufficient for one module; it stops being sufficient once cross-module graph traversal (the platform's actual differentiator) is needed.
- **Elasticsearch → PostgreSQL.** No semantic/full-text search is needed yet; contract and violation lookups are structured queries against indexed columns.
- **Java/Spring Boot contract-registry → folded into the FastAPI app.** Nothing about "contract registry," "deploy validator," and "ingest" needs process-level or language isolation at this scale.

## Consequences
- Operationally simpler local dev and CI (`docker-compose.yml` needs only `postgres`, `redis`, `migrate`, `api`, `worker`, `dashboard` — no Kafka broker, no Neo4j, no Elasticsearch cluster, no JVM toolchain).
- **Upgrade path, when warranted:** re-introduce Kafka when (a) ingestion volume exceeds what a Postgres-polling worker can process, or (b) a second module needs to consume the same traffic stream. Re-introduce Neo4j/Elasticsearch when a second module needs to write to and query the same graph (the platform's compounding-intelligence story from the plan's §5) — at that point the relational edges here map directly onto the planned node/edge schema in §5.1, so this is not a rewrite, only an additive migration.
- The other six modules (TenantTrace, SpecMind, FlowAudit, PipelineGhost, SchemaShift, ContextIQ) are stubbed only (README + "not implemented") and should follow this same single-stack pattern when built, not jump straight to the full plan's infrastructure.
