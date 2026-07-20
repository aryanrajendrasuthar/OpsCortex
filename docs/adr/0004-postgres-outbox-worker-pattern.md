# 4. PostgreSQL outbox pattern for the inference worker

## Status
Accepted

## Context
Per ADR 0002, Kafka is deferred. Traffic samples still need reliable, at-least-once, ordered-per-endpoint processing by a background worker, without requiring a message broker.

## Decision
`TrafficSample` rows carry `status` (`pending`/`processing`/`processed`/`failed`), `attempts`, and `claimed_at` columns and act as the queue directly (the "transactional outbox" pattern). The worker:

1. Claims a batch with `UPDATE ... WHERE id IN (SELECT ... FOR UPDATE SKIP LOCKED) RETURNING *`, grouped by `(service_id, path_template, http_method)` so a batch is coherent for one endpoint.
2. Wakes up promptly via Postgres `LISTEN/NOTIFY` (a trigger on insert calls `pg_notify`), with a periodic poll (default every 5s) as a fallback in case a notification is missed across a worker restart.
3. Marks rows `failed` (dead-lettered) after 3 attempts rather than retrying forever on a poison payload.
4. Purges `processed` rows older than `CONTRACTMESH_SAMPLE_RETENTION_HOURS` (default 24h) so raw traffic bodies don't accumulate unboundedly.

Only one worker replica runs for the MVP. Multiple `api` replicas are safe because `SKIP LOCKED` prevents double-claiming regardless of how many workers exist later.

To avoid a migration race on startup, database migrations run in a dedicated one-shot `migrate` service in `docker-compose.yml`; `api` and `worker` both declare `depends_on: migrate: condition: service_completed_successfully` and never run `alembic upgrade` themselves.

## Consequences
- No broker to operate for local dev or the MVP deployment.
- Near-real-time processing (via `LISTEN/NOTIFY`) without Kafka's operational overhead.
- **Upgrade path:** if a second consumer needs the same traffic stream, or ingest volume exceeds single-worker throughput, replace the outbox with Kafka per ADR 0002 — the `TrafficSample` write becomes a Kafka publish instead, and the worker becomes a consumer group.
