import hashlib
import uuid
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime

from fastapi import Depends, HTTPException, Request, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from contractmesh.core.config import get_settings
from contractmesh.core.db import get_db
from contractmesh.core.models import ApiKey, Role
from contractmesh.core.security.api_keys import hash_api_key
from contractmesh.core.security.jwt import TokenError, decode_access_token


@dataclass(frozen=True)
class Principal:
    org_id: uuid.UUID
    role: Role
    user_id: uuid.UUID | None = None
    api_key_id: uuid.UUID | None = None

    @property
    def actor_type(self) -> str:
        return "api_key" if self.api_key_id else "user"

    @property
    def actor_id(self) -> uuid.UUID:
        return self.api_key_id if self.api_key_id else self.user_id  # type: ignore[return-value]


def rate_limit_key(request: Request) -> str:
    """Rate-limit by caller identity, not just source IP, so a shared corporate
    NAT doesn't over-throttle unrelated callers and a single bad API key can't
    hide behind a shared IP either."""
    auth = request.headers.get("authorization")
    if auth:
        return f"user:{hashlib.sha256(auth.encode()).hexdigest()[:16]}"
    api_key = request.headers.get("x-api-key")
    if api_key:
        return f"key:{hashlib.sha256(api_key.encode()).hexdigest()[:16]}"
    return f"ip:{get_remote_address(request)}"


limiter = Limiter(key_func=rate_limit_key, storage_uri=get_settings().redis_url)


async def get_current_principal(
    request: Request, session: AsyncSession = Depends(get_db)
) -> Principal:
    auth = request.headers.get("authorization")
    if auth and auth.lower().startswith("bearer "):
        token = auth[len("bearer ") :]
        try:
            claims = decode_access_token(token)
        except TokenError as exc:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid or expired token") from exc
        return Principal(
            org_id=uuid.UUID(claims["org_id"]),
            role=Role(claims["role"]),
            user_id=uuid.UUID(claims["sub"]),
        )

    api_key_header = request.headers.get("x-api-key")
    if api_key_header:
        key_hash = hash_api_key(api_key_header)
        result = await session.execute(select(ApiKey).where(ApiKey.key_hash == key_hash))
        key_row = result.scalar_one_or_none()
        if key_row is None or key_row.revoked_at is not None:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid or revoked API key")
        key_row.last_used_at = datetime.now(UTC)
        await session.commit()
        return Principal(org_id=key_row.org_id, role=Role.api_key, api_key_id=key_row.id)

    raise HTTPException(status.HTTP_401_UNAUTHORIZED, "authentication required")


def require_role(*roles: Role):
    async def _check(principal: Principal = Depends(get_current_principal)) -> Principal:
        if principal.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "insufficient permissions")
        return principal

    return _check


def require_any_authenticated(
    principal: Principal = Depends(get_current_principal),
) -> Principal:
    return principal


ALL_ROLES: Sequence[Role] = tuple(Role)
