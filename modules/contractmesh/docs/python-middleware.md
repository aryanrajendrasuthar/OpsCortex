# ContractMesh — Python SDK (`opcortex-contractmesh`)

```bash
pip install opcortex-contractmesh
```

## Inbound sampling (required)

```python
from fastapi import FastAPI
from opcortex_contractmesh import ContractMeshMiddleware

app = FastAPI()
app.add_middleware(
    ContractMeshMiddleware,
    api_key="ocm_live_...",
    service_name="order-service",
    opcortex_url="https://api.opcortex.dev",
    sample_rate=0.1,   # 1-in-10 requests; use 1.0 for demos/low-traffic services
    timeout=2.0,       # seconds, for the fire-and-forget ingest call
)
```

Never blocks or fails the wrapped request — any error reaching ContractMesh is logged and swallowed.

## Outbound consumer tagging (recommended)

If this service calls other instrumented services, use the wrapped client so the callee can auto-discover this service as a consumer (see [ADR 0006](../../../docs/adr/0006-consumer-auto-discovery-via-service-header.md)) instead of requiring a manually-registered contract file:

```python
from opcortex_contractmesh.outbound import instrumented_async_client

async with instrumented_async_client("order-service") as client:
    resp = await client.get("https://billing-service/invoices/123")
```

A synchronous `instrumented_client` is also available for `httpx.Client` use sites.

## What gets sent

For each sampled request: the matched route template (never a raw/regex-guessed URL), HTTP method, status code, the request and response bodies (scrubbed of obvious PII client-side — see `docs/security.md`), and the consumer header if present on the inbound request. Nothing is sent for unsampled requests.

## Dependencies

The SDK deliberately depends only on `httpx` and `starlette` — it must stay lightweight enough to add to any FastAPI/Starlette app without pulling in ContractMesh's own server-side stack (SQLAlchemy, etc.).
