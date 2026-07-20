# ContractMesh — architecture

See the repo-root [`ARCHITECTURE.md`](../../../ARCHITECTURE.md) for the system-wide picture. This page covers ContractMesh-specific detail.

## Endpoint identity

A contract is keyed by `(service_id, path_template, http_method, status_code_class)` — e.g. `order-service / GET /orders/{order_id} / 2xx`. `path_template` is always the framework's matched route pattern (`request.scope["route"].path` in Starlette), never a regex-guessed URL, so `/orders/123` and `/orders/456` are correctly treated as the same endpoint.

## Classifier rules

The classifier (`core/inference/classifier.py`) treats request and response schemas asymmetrically, because they represent opposite promises:

- **Response** = what the provider promises to produce. Breaking: a field removed, a required field becoming optional, a type union widening (e.g. a field that was never null starting to be null).
- **Request** = what the provider promises to accept. Breaking: a field becoming required that wasn't before, a type union narrowing (the provider now accepts less than it used to).

Field removal is always breaking in both directions, on the conservative assumption a consumer may depend on any field that ever existed.

## Sliding window and versioning

Each new batch of ingested samples is folded into the most recent `CONTRACTMESH_INFERENCE_WINDOW` (default 100) **processed** samples for that endpoint, not the full history. A new `ApiContractVersion` is only written when the generalized schema's hash actually changes — most batches change nothing and produce no new version. The very first version for an endpoint is the baseline (`is_baseline=true`) and produces no violations, since there's nothing to compare it against yet.

## Consumer discovery

See [`docs/adr/0006`](../../../docs/adr/0006-consumer-auto-discovery-via-service-header.md). In short: the SDK tags outbound calls with `X-OpsCortex-Service`, and the receiving service's own SDK middleware reports that caller alongside its traffic sample. A manual `POST /api/v1/contracts/{id}/consumers` endpoint exists as a fallback for non-instrumented callers.

## Worker lifecycle

See [`docs/adr/0004`](../../../docs/adr/0004-postgres-outbox-worker-pattern.md). The worker claims one endpoint's pending samples at a time (`SKIP LOCKED`), marks them processed, re-generalizes the window, classifies against the current version if the schema changed, records violations (deduplicated per contract/version/consumer/field), and purges old processed samples on an hourly cadence.
