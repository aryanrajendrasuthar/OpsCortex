import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from contractmesh.api.deps import Principal, get_current_principal
from contractmesh.core.db import get_db
from contractmesh.core.models import ApiContract, ContractConsumer, Service
from contractmesh.core.schemas import ConsumerOut, ServiceOut

router = APIRouter(prefix="/api/v1/services", tags=["services"])


@router.get("", response_model=list[ServiceOut])
async def list_services(
    principal: Principal = Depends(get_current_principal), session: AsyncSession = Depends(get_db)
) -> list[ServiceOut]:
    result = await session.execute(select(Service).where(Service.org_id == principal.org_id))
    return [ServiceOut.model_validate(s, from_attributes=True) for s in result.scalars().all()]


@router.get("/{service_id}/consumers", response_model=list[ConsumerOut])
async def list_consumers(
    service_id: uuid.UUID,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(get_db),
) -> list[ConsumerOut]:
    result = await session.execute(
        select(Service).where(Service.id == service_id, Service.org_id == principal.org_id)
    )
    if result.scalar_one_or_none() is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "service not found")

    result = await session.execute(
        select(ContractConsumer, Service)
        .join(ApiContract, ApiContract.id == ContractConsumer.contract_id)
        .join(Service, Service.id == ContractConsumer.consumer_service_id)
        .where(ApiContract.service_id == service_id)
    )
    return [
        ConsumerOut(
            service_id=consumer_service.id,
            service_name=consumer_service.name,
            auto_discovered=cc.auto_discovered,
            last_seen_at=cc.last_seen_at,
        )
        for cc, consumer_service in result.all()
    ]
