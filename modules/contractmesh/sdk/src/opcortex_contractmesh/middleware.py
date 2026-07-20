"""ASGI middleware for FastAPI/Starlette apps.

Samples 1-in-N requests, captures the framework's matched route template
(never a regex-guessed URL — see docs/adr/0006), scrubs PII client-side, and
fire-and-forgets the sample to the ContractMesh ingestion endpoint. Also
reads an inbound `X-OpsCortex-Service` header (set by a caller using
outbound.py) so this service can be auto-registered as a consumer of
whatever it just called — no manual contract files required.

Never blocks or fails the wrapped app's request/response cycle: any error
talking to ContractMesh is logged and swallowed.
"""

import asyncio
import logging
import random
from collections.abc import AsyncIterator

import httpx
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from opcortex_contractmesh.pii import scrub_json

logger = logging.getLogger(__name__)

CONSUMER_HEADER = "X-OpsCortex-Service"


async def _replay_chunks(chunks: list[bytes]) -> AsyncIterator[bytes]:
    for chunk in chunks:
        yield chunk


def _safe_json(raw: bytes) -> dict | None:
    if not raw:
        return None
    try:
        import json

        parsed = json.loads(raw)
        return parsed if isinstance(parsed, dict) else None
    except (ValueError, UnicodeDecodeError):
        return None


class ContractMeshMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        *,
        api_key: str,
        service_name: str,
        opcortex_url: str = "https://api.opcortex.dev",
        sample_rate: float = 0.1,
        timeout: float = 2.0,
    ):
        super().__init__(app)
        self.api_key = api_key
        self.service_name = service_name
        self.opcortex_url = opcortex_url.rstrip("/")
        self.sample_rate = sample_rate
        self.timeout = timeout

    async def dispatch(self, request: Request, call_next) -> Response:
        should_sample = random.random() < self.sample_rate
        request_body = None
        consumer_service_name = request.headers.get(CONSUMER_HEADER)

        if should_sample:
            request_body = _safe_json(await request.body())

        response = await call_next(request)

        if should_sample:
            route = request.scope.get("route")
            path_template = route.path if route is not None else request.url.path

            chunks = [chunk async for chunk in response.body_iterator]
            response.body_iterator = _replay_chunks(chunks)
            response_body = _safe_json(b"".join(chunks))

            asyncio.create_task(
                self._send_sample(
                    path_template=path_template,
                    http_method=request.method,
                    status_code=response.status_code,
                    request_body=request_body,
                    response_body=response_body,
                    consumer_service_name=consumer_service_name,
                )
            )

        return response

    async def _send_sample(
        self,
        *,
        path_template: str,
        http_method: str,
        status_code: int,
        request_body: dict | None,
        response_body: dict | None,
        consumer_service_name: str | None,
    ) -> None:
        payload = {
            "service_name": self.service_name,
            "path_template": path_template,
            "http_method": http_method,
            "status_code": status_code,
            "request_body": scrub_json(request_body),
            "response_body": scrub_json(response_body),
            "consumer_service_name": consumer_service_name,
        }
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                await client.post(
                    f"{self.opcortex_url}/api/v1/ingest",
                    json=payload,
                    headers={"X-API-Key": self.api_key},
                )
        except httpx.HTTPError:
            logger.warning("ContractMesh ingest failed; continuing without it", exc_info=True)
