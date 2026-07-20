import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from contractmesh.api.deps import Principal, get_current_principal, limiter, require_role
from contractmesh.api.middleware.audit import record_audit_event
from contractmesh.core.config import get_settings
from contractmesh.core.db import get_db
from contractmesh.core.models import ApiKey, Organisation, Role, User
from contractmesh.core.schemas import (
    ApiKeyCreateRequest,
    ApiKeyCreateResponse,
    LoginRequest,
    MfaEnrollResponse,
    MfaVerifyRequest,
    RegisterRequest,
    TokenResponse,
)
from contractmesh.core.security import totp
from contractmesh.core.security.api_keys import generate_api_key
from contractmesh.core.security.brute_force import (
    clear_failed_logins,
    is_locked_out,
    record_failed_login,
)
from contractmesh.core.security.jwt import TokenError, create_access_token
from contractmesh.core.security.passwords import hash_password, verify_password
from contractmesh.core.security.refresh import (
    RefreshTokenReuseError,
    issue_refresh_token,
    rotate_refresh_token,
)

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

REFRESH_COOKIE_NAME = "opcortex_refresh_token"


def _set_refresh_cookie(response: Response, token: str) -> None:
    settings = get_settings()
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=token,
        httponly=True,
        secure=settings.is_production,
        samesite="strict",
        max_age=settings.contractmesh_refresh_token_ttl_days * 24 * 3600,
        path="/api/v1/auth",
    )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
async def register(
    request: Request, body: RegisterRequest, response: Response, session: AsyncSession = Depends(get_db)
) -> TokenResponse:
    existing = await session.execute(select(User).where(User.email == body.email))
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "email already registered")

    org = Organisation(name=body.org_name)
    session.add(org)
    await session.flush()

    user = User(
        org_id=org.id,
        email=body.email,
        password_hash=hash_password(body.password),
        role=Role.owner,
    )
    session.add(user)
    await session.commit()

    settings = get_settings()
    access_token = create_access_token(user_id=user.id, org_id=org.id, role=user.role.value)
    refresh_token = await issue_refresh_token(
        session, user_id=user.id, ttl_days=settings.contractmesh_refresh_token_ttl_days
    )
    _set_refresh_cookie(response, refresh_token)
    await record_audit_event(
        session,
        org_id=org.id,
        actor_type="user",
        actor_id=user.id,
        action="register",
        resource_type="organisation",
        resource_id=str(org.id),
    )
    return TokenResponse(access_token=access_token)


@router.post("/login", response_model=TokenResponse)
@limiter.limit("20/minute")
async def login(
    request: Request, body: LoginRequest, response: Response, session: AsyncSession = Depends(get_db)
) -> TokenResponse:
    if await is_locked_out(body.email):
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS, "too many failed attempts; try again later"
        )

    result = await session.execute(select(User).where(User.email == body.email))
    user = result.scalar_one_or_none()

    if user is None or not user.is_active or not verify_password(body.password, user.password_hash):
        await record_failed_login(body.email)
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid credentials")

    if user.mfa_secret:
        if not body.totp_code:
            return TokenResponse(access_token="", mfa_required=True)
        if not totp.verify_code(user.mfa_secret, body.totp_code):
            await record_failed_login(body.email)
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid MFA code")

    await clear_failed_logins(body.email)

    settings = get_settings()
    access_token = create_access_token(user_id=user.id, org_id=user.org_id, role=user.role.value)
    refresh_token = await issue_refresh_token(
        session, user_id=user.id, ttl_days=settings.contractmesh_refresh_token_ttl_days
    )
    _set_refresh_cookie(response, refresh_token)
    await record_audit_event(
        session,
        org_id=user.org_id,
        actor_type="user",
        actor_id=user.id,
        action="login",
        resource_type="user",
        resource_id=str(user.id),
    )
    return TokenResponse(access_token=access_token)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    request: Request, response: Response, session: AsyncSession = Depends(get_db)
) -> TokenResponse:
    token = request.cookies.get(REFRESH_COOKIE_NAME)
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "no refresh token")

    settings = get_settings()
    try:
        user_id, new_refresh_token = await rotate_refresh_token(
            session, token=token, ttl_days=settings.contractmesh_refresh_token_ttl_days
        )
    except RefreshTokenReuseError as exc:
        response.delete_cookie(REFRESH_COOKIE_NAME, path="/api/v1/auth")
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "refresh token reuse detected") from exc
    except TokenError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid refresh token") from exc

    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one()
    _set_refresh_cookie(response, new_refresh_token)
    access_token = create_access_token(user_id=user.id, org_id=user.org_id, role=user.role.value)
    return TokenResponse(access_token=access_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(request: Request, response: Response) -> None:
    response.delete_cookie(REFRESH_COOKIE_NAME, path="/api/v1/auth")


@router.post("/mfa/enroll", response_model=MfaEnrollResponse)
async def mfa_enroll(
    principal: Principal = Depends(get_current_principal), session: AsyncSession = Depends(get_db)
) -> MfaEnrollResponse:
    if principal.user_id is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "MFA enrollment requires a user session")
    result = await session.execute(select(User).where(User.id == principal.user_id))
    user = result.scalar_one()
    secret = totp.generate_secret()
    user.mfa_secret = secret
    await session.commit()
    return MfaEnrollResponse(secret=secret, provisioning_uri=totp.provisioning_uri(secret, email=user.email))


@router.post("/mfa/verify", status_code=status.HTTP_204_NO_CONTENT)
async def mfa_verify(
    body: MfaVerifyRequest,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(get_db),
) -> None:
    if principal.user_id is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "MFA verification requires a user session")
    result = await session.execute(select(User).where(User.id == principal.user_id))
    user = result.scalar_one()
    if not user.mfa_secret or not totp.verify_code(user.mfa_secret, body.totp_code):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid MFA code")


@router.post("/api-keys", response_model=ApiKeyCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_api_key(
    body: ApiKeyCreateRequest,
    principal: Principal = Depends(require_role(Role.owner, Role.admin)),
    session: AsyncSession = Depends(get_db),
) -> ApiKeyCreateResponse:
    full_key, prefix, key_hash = generate_api_key()
    row = ApiKey(
        org_id=principal.org_id,
        name=body.name,
        key_prefix=prefix,
        key_hash=key_hash,
        created_by_user_id=principal.user_id,
    )
    session.add(row)
    await session.commit()
    await record_audit_event(
        session,
        org_id=principal.org_id,
        actor_type=principal.actor_type,
        actor_id=principal.actor_id,
        action="api_key.create",
        resource_type="api_key",
        resource_id=str(row.id),
    )
    return ApiKeyCreateResponse(
        id=row.id, name=row.name, key_prefix=prefix, api_key=full_key, created_at=row.created_at
    )


@router.delete("/api-keys/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_api_key(
    key_id: uuid.UUID,
    principal: Principal = Depends(require_role(Role.owner, Role.admin)),
    session: AsyncSession = Depends(get_db),
) -> None:
    result = await session.execute(
        select(ApiKey).where(ApiKey.id == key_id, ApiKey.org_id == principal.org_id)
    )
    key_row = result.scalar_one_or_none()
    if key_row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "API key not found")

    key_row.revoked_at = datetime.now(UTC)
    await session.commit()
    await record_audit_event(
        session,
        org_id=principal.org_id,
        actor_type=principal.actor_type,
        actor_id=principal.actor_id,
        action="api_key.revoke",
        resource_type="api_key",
        resource_id=str(key_id),
    )
