# ContractMesh — quick start

ContractMesh passively infers API contracts from real traffic between your services and blocks a deploy that would break a downstream consumer — with no manually-authored contract files.

## 1. Run the platform locally

```bash
cp .env.example .env
# fill in CONTRACTMESH_FIELD_ENCRYPTION_KEY — see the comment in .env.example
modules/contractmesh/scripts/gen-dev-keys.sh
docker compose up --build
```

This starts PostgreSQL, Redis, the ContractMesh API (`:8000`), the inference worker, and the dashboard (`:3000`).

## 2. Get an API key

Register an organization and mint an API key (or open the dashboard at `http://localhost:3000` and do this through the UI):

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"org_name": "Acme", "email": "you@acme.com", "password": "a-strong-passphrase"}'
# -> {"access_token": "...", ...}

curl -X POST http://localhost:8000/api/v1/auth/api-keys \
  -H "Authorization: Bearer <access_token>" -H "Content-Type: application/json" \
  -d '{"name": "ci"}'
# -> {"api_key": "ocm_live_...", ...}  (shown once — store it now)
```

## 3. Instrument your service

```bash
pip install opcortex-contractmesh
```

```python
from fastapi import FastAPI
from opcortex_contractmesh import ContractMeshMiddleware

app = FastAPI()
app.add_middleware(
    ContractMeshMiddleware,
    api_key="ocm_live_...",
    service_name="order-service",
    opcortex_url="http://localhost:8000",
)
```

If this service calls other instrumented services, use the outbound client wrapper so the callee can auto-discover it as a consumer (see `docs/adr/0006` at the repo root):

```python
from opcortex_contractmesh.outbound import instrumented_async_client

async with instrumented_async_client("order-service") as client:
    resp = await client.get("http://billing-service/invoices/123")
```

Traffic starts flowing immediately. Once at least `CONTRACTMESH_MIN_SAMPLES_FOR_INFERENCE` (default 20) requests hit an endpoint, the worker establishes a baseline contract — see `GET /api/v1/contracts`.

## 4. Gate your deploys

```yaml
- uses: ./modules/contractmesh/github-action
  with:
    service-name: order-service
    version: ${{ github.sha }}
    api-key: ${{ secrets.OPCORTEX_API_KEY }}
    fail-on-breaking: true
```

## 5. See it work end-to-end

```bash
python scripts/demo/walkthrough.py
```

This runs two instrumented demo services, generates a baseline, introduces a real breaking change, and shows `/api/v1/validate` catching it — the same call your CI job makes.

## More

- [`architecture.md`](./architecture.md) — data flow and design
- [`configuration.md`](./configuration.md) — every environment variable
- [`security.md`](./security.md) — PII scrubbing, encryption, auth
- [`troubleshooting.md`](./troubleshooting.md)
- [`github-action.md`](./github-action.md)
- [`python-middleware.md`](./python-middleware.md)
