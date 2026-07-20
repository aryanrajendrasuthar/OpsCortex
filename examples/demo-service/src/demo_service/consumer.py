"""Demo consumer — 'billing-service'. Calls order-service via an
instrumented httpx client so order-service's middleware can auto-discover
billing-service as a real consumer (see docs/adr/0006), instead of a
manually-seeded fixture."""

import os

from fastapi import FastAPI

from opcortex_contractmesh import ContractMeshMiddleware
from opcortex_contractmesh.outbound import instrumented_async_client

app = FastAPI(title="demo billing-service")

PROVIDER_URL = os.environ.get("PROVIDER_URL", "http://localhost:9001")


@app.get("/invoices/{order_id}")
async def get_invoice(order_id: int) -> dict:
    async with instrumented_async_client("billing-service") as client:
        resp = await client.get(f"{PROVIDER_URL}/orders/{order_id}")
        order = resp.json()
    return {"invoice_for_order": order_id, "amount_due": order.get("total")}


app.add_middleware(
    ContractMeshMiddleware,
    api_key=os.environ["CONTRACTMESH_API_KEY"],
    service_name="billing-service",
    opcortex_url=os.environ.get("CONTRACTMESH_API_URL", "http://localhost:8000"),
    sample_rate=1.0,
)
