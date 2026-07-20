from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response


class BodySizeLimitMiddleware(BaseHTTPMiddleware):
    """Rejects oversized request bodies before they reach JSON parsing or the DB.

    Starlette/FastAPI do not cap request body size by default; without this, a
    single oversized payload to /ingest could exhaust memory or disk.
    """

    def __init__(self, app, max_bytes: int):
        super().__init__(app)
        self.max_bytes = max_bytes

    async def dispatch(self, request: Request, call_next) -> Response:
        content_length = request.headers.get("content-length")
        if content_length is not None and int(content_length) > self.max_bytes:
            return JSONResponse(
                {"detail": f"request body exceeds {self.max_bytes} bytes"}, status_code=413
            )
        return await call_next(request)
