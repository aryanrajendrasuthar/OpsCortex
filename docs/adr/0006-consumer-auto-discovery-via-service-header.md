# 6. Consumer auto-discovery via a propagated service header

## Status
Accepted

## Context
ContractMesh's stated purpose (plan §6.1) is "zero manual contract files." An earlier draft of this design used a manually-populated `ContractConsumer` join table to record which services consume which contracts — that would have silently contradicted the module's core promise, since a customer would have to hand-maintain consumer relationships exactly like the manual contract files the product exists to eliminate.

## Decision
The SDK middleware (`opcortex-contractmesh`) does two things in one instrumented app:
1. **Inbound**: samples 1-in-N requests to the app itself, capturing the route's **matched path template** (e.g. `/orders/{order_id}` from `request.scope["route"].path`, not a regex-guessed raw URL) for schema inference.
2. **Outbound** (optional wrapper around `httpx.Client`/`requests.Session`): injects an `X-OpsCortex-Service: <this-app's-service-name>` header on outgoing calls the instrumented app makes to other instrumented services.

When a provider service receives a request carrying `X-OpsCortex-Service`, its middleware reports that caller name alongside the sampled traffic. The worker upserts a `ContractConsumer` row (`auto_discovered = true`) from that signal — no manual registration required for any service that uses the SDK on both sides of a call.

A manual `POST /api/v1/contracts/{id}/consumers` endpoint remains as a fallback for callers that can't adopt the SDK (e.g. an external frontend, a third-party caller) — `auto_discovered = false` on those rows.

## Consequences
- The demo/golden-path scenario (provider + consumer, both instrumented) produces a real, passively-discovered consumer edge, not a fixture — making "first deploy blocked" an honest claim rather than one propped up by manually seeded data.
- Consumers that never adopt the SDK are invisible to auto-discovery; the manual fallback exists precisely for that gap and should be surfaced in the dashboard as a lower-confidence/manually-added state.
