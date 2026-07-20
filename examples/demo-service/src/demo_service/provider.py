"""Demo provider — 'order-service'. Its /orders/{order_id} response contract
is what the golden-path walkthrough breaks on purpose to prove ContractMesh
catches it. See scripts/demo/walkthrough.py."""

import os

from fastapi import FastAPI

from opcortex_contractmesh import ContractMeshMiddleware

app = FastAPI(title="demo order-service")

_state = {"breaking_change_enabled": False}


@app.post("/admin/toggle-breaking")
def toggle_breaking() -> dict:
    _state["breaking_change_enabled"] = not _state["breaking_change_enabled"]
    return _state


@app.get("/orders/{order_id}")
def get_order(order_id: int) -> dict:
    body = {"order_id": order_id, "customer_email": "customer@example.com", "total": 42.50}
    if _state["breaking_change_enabled"]:
        del body["customer_email"]  # simulated breaking response-schema change
    return body


app.add_middleware(
    ContractMeshMiddleware,
    api_key=os.environ["CONTRACTMESH_API_KEY"],
    service_name="order-service",
    opcortex_url=os.environ.get("CONTRACTMESH_API_URL", "http://localhost:8000"),
    sample_rate=1.0,  # sample everything so the demo is fast and deterministic
)
