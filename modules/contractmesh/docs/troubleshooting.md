# ContractMesh — troubleshooting

**No contract appears for my endpoint.** You need at least `CONTRACTMESH_MIN_SAMPLES_FOR_INFERENCE` (default 20) samples in the current window before a baseline is established. Check `GET /api/v1/services` to confirm your service was even discovered — if not, the SDK middleware may not be receiving traffic, or `opcortex_url`/`api_key` are misconfigured.

**My consumer isn't showing up under a service's consumers.** Consumer auto-discovery requires the *caller* to use `instrumented_async_client`/`instrumented_client` from `opcortex_contractmesh.outbound` so the `X-OpsCortex-Service` header is sent, **and** the *callee* to have `ContractMeshMiddleware` installed to read it. If the caller can't adopt the SDK, use the manual fallback: `POST /api/v1/contracts/{id}/consumers`.

**`/api/v1/validate` always returns `baseline: true`.** This means no contract for that service has an established version yet — see the first item above.

**A schema change I expected to be additive is showing as breaking (or vice versa).** Re-read the direction-aware rules in [`architecture.md`](./architecture.md) — request and response schemas are evaluated with opposite breaking/additive rules on purpose. If a nullability change is being flagged and you don't want that, set `CONTRACTMESH_STRICT_NULLABILITY=false`.

**Violations aren't getting an `llm_explanation`.** This only happens if `ANTHROPIC_API_KEY` is set and the enrichment call succeeds — it's optional and the deterministic `severity` classification is complete without it. Check worker logs for an "LLM enrichment failed" warning.

**The demo walkthrough times out waiting for a baseline contract.** Confirm `docker compose up` is fully healthy (`docker compose ps`) and that the `seed` service completed (check `.secrets/demo/demo_api_key` exists on the host).

**Worker or API logs show `cache lookup failed for type <oid>` after a migration.** asyncpg caches prepared statements against Postgres type OIDs (including custom enum types like `traffic_sample_status`). If you drop and recreate those types on a live database (e.g. reapplying migrations out of band), containers with existing connections need to be restarted (`docker compose restart api worker`) to drop their stale connection pools — this isn't specific to ContractMesh, it's inherent to asyncpg's statement caching.

**`alembic upgrade head` fails with a foreign key error.** `ApiContract.current_version_id` references `api_contract_versions`, which itself references `api_contracts` — this circular pair is resolved with `use_alter=True` in the model. If you hand-wrote a migration, make sure the FK is added via a separate `ALTER TABLE` step, not inline in `CREATE TABLE`.
