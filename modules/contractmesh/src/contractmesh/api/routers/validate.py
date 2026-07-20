from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from contractmesh.api.deps import Principal, get_current_principal, limiter
from contractmesh.api.middleware.audit import record_audit_event
from contractmesh.core.db import get_db
from contractmesh.core.models import (
    ApiContract,
    Service,
    Violation,
    ViolationSeverity,
    ViolationStatus,
)
from contractmesh.core.schemas import ValidateRequest, ValidateResponse, ViolationOut

router = APIRouter(prefix="/api/v1", tags=["validate"])


@router.post("/validate", response_model=ValidateResponse)
@limiter.limit("120/minute")
async def validate_deploy(
    request: Request,
    body: ValidateRequest,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(get_db),
) -> ValidateResponse:
    result = await session.execute(
        select(Service).where(Service.org_id == principal.org_id, Service.name == body.service_name)
    )
    service = result.scalar_one_or_none()

    if service is None:
        return ValidateResponse(
            service_name=body.service_name,
            version=body.version,
            baseline=True,
            passed=True,
            breaking_violations=[],
            additive_violations=[],
        )

    contracts_result = await session.execute(
        select(ApiContract).where(ApiContract.service_id == service.id)
    )
    contracts = contracts_result.scalars().all()
    current_version_ids = [c.current_version_id for c in contracts if c.current_version_id]

    baseline = len(current_version_ids) == 0
    breaking: list[ViolationOut] = []
    additive: list[ViolationOut] = []

    if current_version_ids:
        violations_result = await session.execute(
            select(Violation).where(
                Violation.to_version_id.in_(current_version_ids),
                Violation.status == ViolationStatus.open,
            )
        )
        for v in violations_result.scalars().all():
            out = ViolationOut.model_validate(v, from_attributes=True)
            if v.severity == ViolationSeverity.breaking:
                breaking.append(out)
            else:
                additive.append(out)

    passed = not breaking or body.override_breaking
    overridden = bool(breaking) and body.override_breaking

    if overridden:
        await record_audit_event(
            session,
            org_id=principal.org_id,
            actor_type=principal.actor_type,
            actor_id=principal.actor_id,
            action="validate.override_breaking",
            resource_type="service",
            resource_id=str(service.id),
            metadata={"version": body.version, "breaking_count": len(breaking)},
        )

    await record_audit_event(
        session,
        org_id=principal.org_id,
        actor_type=principal.actor_type,
        actor_id=principal.actor_id,
        action="validate.check",
        resource_type="service",
        resource_id=str(service.id),
        metadata={"version": body.version, "passed": passed},
    )

    return ValidateResponse(
        service_name=body.service_name,
        version=body.version,
        baseline=baseline,
        passed=passed,
        breaking_violations=breaking,
        additive_violations=additive,
        overridden=overridden,
    )
