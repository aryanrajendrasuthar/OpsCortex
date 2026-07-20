from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from contractmesh.api.deps import limiter
from contractmesh.api.middleware.body_size_limit import BodySizeLimitMiddleware
from contractmesh.api.middleware.security_headers import SecurityHeadersMiddleware
from contractmesh.api.routers import auth, contracts, ingest, services, validate, violations
from contractmesh.core.config import get_settings

settings = get_settings()

app = FastAPI(title="OpsCortex ContractMesh", version="0.1.0")

app.state.limiter = limiter
# slowapi's handler signature doesn't line up with Starlette's typed exception
# handler protocol exactly (slowapi's own typing, not a defect here).
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)  # type: ignore[arg-type]

app.add_middleware(SlowAPIMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(BodySizeLimitMiddleware, max_bytes=settings.contractmesh_max_ingest_body_bytes)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(ingest.router)
app.include_router(contracts.router)
app.include_router(services.router)
app.include_router(violations.router)
app.include_router(validate.router)


@app.get("/api/v1/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
