import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from contractmesh.core.models import RefreshToken
from contractmesh.core.security.jwt import TokenError, create_refresh_token, decode_refresh_token


class RefreshTokenReuseError(Exception):
    """Raised when a revoked/already-replaced refresh token is presented again.

    This is the standard signal that a refresh token was stolen and replayed —
    the entire token family has just been revoked as a precaution.
    """


async def issue_refresh_token(session: AsyncSession, *, user_id: uuid.UUID, ttl_days: int) -> str:
    jti = uuid.uuid4()
    family_id = uuid.uuid4()
    row = RefreshToken(
        user_id=user_id,
        family_id=family_id,
        jti=jti,
        expires_at=datetime.now(UTC) + timedelta(days=ttl_days),
    )
    session.add(row)
    await session.commit()
    return create_refresh_token(user_id=user_id, jti=jti, family_id=family_id, ttl_days=ttl_days)


async def rotate_refresh_token(session: AsyncSession, *, token: str, ttl_days: int) -> tuple[uuid.UUID, str]:
    """Validate and rotate a refresh token. Returns (user_id, new_refresh_token).

    Raises TokenError for an invalid/expired token, RefreshTokenReuseError if the
    token was already revoked or replaced (and revokes the whole family as a side effect).
    """
    claims = decode_refresh_token(token)
    jti = uuid.UUID(claims["jti"])
    family_id = uuid.UUID(claims["family_id"])
    user_id = uuid.UUID(claims["sub"])

    result = await session.execute(select(RefreshToken).where(RefreshToken.jti == jti))
    row = result.scalar_one_or_none()
    if row is None:
        raise TokenError("unknown refresh token")

    if row.revoked_at is not None or row.replaced_by_jti is not None:
        await session.execute(
            update(RefreshToken)
            .where(RefreshToken.family_id == family_id, RefreshToken.revoked_at.is_(None))
            .values(revoked_at=datetime.now(UTC))
        )
        await session.commit()
        raise RefreshTokenReuseError(f"refresh token family {family_id} revoked due to reuse")

    new_jti = uuid.uuid4()
    new_row = RefreshToken(
        user_id=user_id,
        family_id=family_id,
        jti=new_jti,
        expires_at=datetime.now(UTC) + timedelta(days=ttl_days),
    )
    row.revoked_at = datetime.now(UTC)
    row.replaced_by_jti = new_jti
    session.add(new_row)
    await session.commit()

    new_token = create_refresh_token(
        user_id=user_id, jti=new_jti, family_id=family_id, ttl_days=ttl_days
    )
    return user_id, new_token
