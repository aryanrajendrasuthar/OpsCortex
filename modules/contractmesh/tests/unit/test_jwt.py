import uuid
from datetime import UTC

import jwt as pyjwt
import pytest

from contractmesh.core.security.jwt import (
    TokenError,
    create_access_token,
    create_refresh_token,
    decode_access_token,
    decode_refresh_token,
)


def test_access_token_roundtrip():
    user_id, org_id = uuid.uuid4(), uuid.uuid4()
    token = create_access_token(user_id=user_id, org_id=org_id, role="owner")
    claims = decode_access_token(token)
    assert claims["sub"] == str(user_id)
    assert claims["org_id"] == str(org_id)
    assert claims["role"] == "owner"


def test_access_token_rejects_alg_none_confusion():
    """Never trust the token's own `alg` header — decode must pin RS256 explicitly."""
    claims = {"sub": "x", "org_id": "y", "role": "owner", "type": "access"}
    forged = pyjwt.encode(claims, key="", algorithm="none")
    with pytest.raises(TokenError):
        decode_access_token(forged)


def test_access_token_rejects_refresh_token_type():
    user_id = uuid.uuid4()
    refresh = create_refresh_token(
        user_id=user_id, jti=uuid.uuid4(), family_id=uuid.uuid4(), ttl_days=7
    )
    with pytest.raises(TokenError):
        decode_access_token(refresh)


def test_refresh_token_roundtrip():
    user_id, jti, family_id = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    token = create_refresh_token(user_id=user_id, jti=jti, family_id=family_id, ttl_days=7)
    claims = decode_refresh_token(token)
    assert claims["sub"] == str(user_id)
    assert claims["jti"] == str(jti)
    assert claims["family_id"] == str(family_id)


def test_expired_token_is_rejected():
    from datetime import datetime, timedelta

    import jwt as raw_jwt

    from contractmesh.core.security.jwt import _private_key

    payload = {
        "sub": "x",
        "org_id": "y",
        "role": "owner",
        "type": "access",
        "iat": datetime.now(UTC) - timedelta(hours=1),
        "exp": datetime.now(UTC) - timedelta(minutes=1),
    }
    expired = raw_jwt.encode(payload, _private_key(), algorithm="RS256")
    with pytest.raises(TokenError):
        decode_access_token(expired)
