import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from contractmesh.api.deps import Principal, get_current_principal
from contractmesh.api.routers.ingest import _get_or_create_service, _upsert_consumer
from contractmesh.core.db import get_db
from contractmesh.core.models import ApiContract, ApiContractVersion, Service
from contractmesh.core.schemas import (
    AddConsumerRequest,
    ContractOut,
    ContractVersionOut,
)

router = APIRouter(prefix="/api/v1/contracts", tags=["contracts"])


async def _contract_or_404(session: AsyncSession, *, contract_id: uuid.UUID, org_id) -> ApiContract:
    result = await session.execute(
        select(ApiContract)
        .join(Service, Service.id == ApiContract.service_id)
        .where(ApiContract.id == contract_id, Service.org_id == org_id)
    )
    contract = result.scalar_one_or_none()
    if contract is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "contract not found")
    return contract


def _to_out(contract: ApiContract, current_version: ApiContractVersion | None) -> ContractOut:
    return ContractOut(
        id=contract.id,
        service_id=contract.service_id,
        path_template=contract.path_template,
        http_method=contract.http_method,
        status_code_class=contract.status_code_class,
        current_version=(
            ContractVersionOut.model_validate(current_version, from_attributes=True)
            if current_version
            else None
        ),
    )


@router.get("", response_model=list[ContractOut])
async def list_contracts(
    principal: Principal = Depends(get_current_principal), session: AsyncSession = Depends(get_db)
) -> list[ContractOut]:
    result = await session.execute(
        select(ApiContract)
        .join(Service, Service.id == ApiContract.service_id)
        .where(Service.org_id == principal.org_id)
    )
    contracts = result.scalars().all()
    out = []
    for contract in contracts:
        current_version = None
        if contract.current_version_id:
            v = await session.execute(
                select(ApiContractVersion).where(ApiContractVersion.id == contract.current_version_id)
            )
            current_version = v.scalar_one_or_none()
        out.append(_to_out(contract, current_version))
    return out


@router.get("/{contract_id}", response_model=ContractOut)
async def get_contract(
    contract_id: uuid.UUID,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(get_db),
) -> ContractOut:
    contract = await _contract_or_404(session, contract_id=contract_id, org_id=principal.org_id)
    current_version = None
    if contract.current_version_id:
        v = await session.execute(
            select(ApiContractVersion).where(ApiContractVersion.id == contract.current_version_id)
        )
        current_version = v.scalar_one_or_none()
    return _to_out(contract, current_version)


@router.get("/{contract_id}/versions", response_model=list[ContractVersionOut])
async def get_contract_versions(
    contract_id: uuid.UUID,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(get_db),
) -> list[ContractVersionOut]:
    await _contract_or_404(session, contract_id=contract_id, org_id=principal.org_id)
    result = await session.execute(
        select(ApiContractVersion)
        .where(ApiContractVersion.contract_id == contract_id)
        .order_by(ApiContractVersion.version_number)
    )
    return [
        ContractVersionOut.model_validate(v, from_attributes=True) for v in result.scalars().all()
    ]


@router.post("/{contract_id}/consumers", status_code=status.HTTP_204_NO_CONTENT)
async def add_consumer(
    contract_id: uuid.UUID,
    body: AddConsumerRequest,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(get_db),
) -> None:
    """Manual fallback for callers that can't adopt the SDK (see ADR 0006).
    Auto-discovery via the X-OpsCortex-Service header remains the primary path."""
    contract = await _contract_or_404(session, contract_id=contract_id, org_id=principal.org_id)
    consumer_service = await _get_or_create_service(
        session, org_id=principal.org_id, name=body.consumer_service_name
    )
    await _upsert_consumer(
        session,
        contract_id=contract.id,
        consumer_service_id=consumer_service.id,
        auto_discovered=False,
    )
    await session.commit()
