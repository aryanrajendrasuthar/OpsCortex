"""Outbound call instrumentation: injects `X-OpsCortex-Service` on requests an
instrumented app makes to other instrumented services, so the receiving
service's ContractMeshMiddleware can auto-register this app as a consumer
(see docs/adr/0006). This is what makes consumer discovery passive instead
of a manually-maintained list.
"""

import httpx

from opcortex_contractmesh.middleware import CONSUMER_HEADER


def instrumented_async_client(service_name: str, **kwargs) -> httpx.AsyncClient:
    """An httpx.AsyncClient that identifies this service on every outbound call."""
    headers = kwargs.pop("headers", {}) or {}
    headers[CONSUMER_HEADER] = service_name
    return httpx.AsyncClient(headers=headers, **kwargs)


def instrumented_client(service_name: str, **kwargs) -> httpx.Client:
    """Synchronous equivalent of instrumented_async_client."""
    headers = kwargs.pop("headers", {}) or {}
    headers[CONSUMER_HEADER] = service_name
    return httpx.Client(headers=headers, **kwargs)
