import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from contractmesh.api.deps import Principal, get_current_principal
from contractmesh.api.middleware.audit import record_audit_event
from contractmesh.core.db import get_db
from contractmesh.core.models import ApiContract, Service, Violation, ViolationStatus
from contractmesh.core.schemas import ResolveViolationRequest, ViolationOut

router = APIRouter(prefix="/api/v1/violations", tags=["violations"])


@router.get("", response_model=list[ViolationOut])
async def list_violations(
    principal: Principal = Depends(get_current_principal), session: AsyncSession = Depends(get_db)
) -> list[ViolationOut]:
    result = await session.execute(
        select(Violation)
        .join(ApiContract, ApiContract.id == Violation.contract_id)
        .join(Service, Service.id == ApiContract.service_id)
        .where(Service.org_id == principal.org_id)
        .order_by(Violation.created_at.desc())
    )
    return [ViolationOut.model_validate(v, from_attributes=True) for v in result.scalars().all()]


@router.post("/{violation_id}/resolve", response_model=ViolationOut)
async def resolve_violation(
    violation_id: uuid.UUID,
    body: ResolveViolationRequest,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(get_db),
) -> ViolationOut:
    result = await session.execute(
        select(Violation)
        .join(ApiContract, ApiContract.id == Violation.contract_id)
        .join(Service, Service.id == ApiContract.service_id)
        .where(Violation.id == violation_id, Service.org_id == principal.org_id)
    )
    violation = result.scalar_one_or_none()
    if violation is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "violation not found")

    violation.status = ViolationStatus.resolved
    violation.resolved_by = principal.user_id
    violation.resolved_at = datetime.now(UTC)
    await session.commit()

    await record_audit_event(
        session,
        org_id=principal.org_id,
        actor_type=principal.actor_type,
        actor_id=principal.actor_id,
        action="violation.resolve",
        resource_type="violation",
        resource_id=str(violation_id),
        metadata={"note": body.resolution_note} if body.resolution_note else None,
    )
    return ViolationOut.model_validate(violation, from_attributes=True)
