import uuid
from datetime import UTC, datetime, timedelta
from functools import lru_cache
from pathlib import Path

import jwt as pyjwt

from contractmesh.core.config import get_settings

ALGORITHM = "RS256"


class TokenError(Exception):
    pass


@lru_cache
def _private_key() -> str:
    return Path(get_settings().contractmesh_jwt_private_key_path).read_text()


@lru_cache
def _public_key() -> str:
    return Path(get_settings().contractmesh_jwt_public_key_path).read_text()


def create_access_token(
    *, user_id: uuid.UUID, org_id: uuid.UUID, role: str, private_key: str | None = None
) -> str:
    settings = get_settings()
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "org_id": str(org_id),
        "role": role,
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=settings.contractmesh_access_token_ttl_minutes),
    }
    return pyjwt.encode(payload, private_key or _private_key(), algorithm=ALGORITHM)


def decode_access_token(token: str, *, public_key: str | None = None) -> dict:
    try:
        claims = pyjwt.decode(
            token,
            public_key or _public_key(),
            algorithms=[ALGORITHM],  # never trust the token's own `alg` header
            options={"require": ["exp", "iat", "sub", "org_id", "role", "type"]},
        )
    except pyjwt.PyJWTError as exc:
        raise TokenError(str(exc)) from exc

    if claims.get("type") != "access":
        raise TokenError("not an access token")
    return claims


def create_refresh_token(
    *,
    user_id: uuid.UUID,
    jti: uuid.UUID,
    family_id: uuid.UUID,
    ttl_days: int,
    private_key: str | None = None,
) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "jti": str(jti),
        "family_id": str(family_id),
        "type": "refresh",
        "iat": now,
        "exp": now + timedelta(days=ttl_days),
    }
    return pyjwt.encode(payload, private_key or _private_key(), algorithm=ALGORITHM)


def decode_refresh_token(token: str, *, public_key: str | None = None) -> dict:
    try:
        claims = pyjwt.decode(
            token,
            public_key or _public_key(),
            algorithms=[ALGORITHM],
            options={"require": ["exp", "iat", "sub", "jti", "family_id", "type"]},
        )
    except pyjwt.PyJWTError as exc:
        raise TokenError(str(exc)) from exc

    if claims.get("type") != "refresh":
        raise TokenError("not a refresh token")
    return claims
