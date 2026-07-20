from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from contractmesh.api.deps import Principal, get_current_principal, limiter
from contractmesh.core.db import get_db
from contractmesh.core.models import ApiContract, ContractConsumer, Service, TrafficSample
from contractmesh.core.pii import scrub_json
from contractmesh.core.schemas import IngestResponse, IngestSampleRequest
from contractmesh.core.security.crypto import encrypt_json

router = APIRouter(prefix="/api/v1", tags=["ingest"])


async def _get_or_create_service(session: AsyncSession, *, org_id, name: str) -> Service:
    result = await session.execute(
        select(Service).where(Service.org_id == org_id, Service.name == name)
    )
    service = result.scalar_one_or_none()
    if service is None:
        service = Service(org_id=org_id, name=name)
        session.add(service)
        await session.flush()
    return service


async def _get_or_create_contract(
    session: AsyncSession, *, service_id, path_template: str, http_method: str, status_code_class: str
) -> ApiContract:
    result = await session.execute(
        select(ApiContract).where(
            ApiContract.service_id == service_id,
            ApiContract.path_template == path_template,
            ApiContract.http_method == http_method,
            ApiContract.status_code_class == status_code_class,
        )
    )
    contract = result.scalar_one_or_none()
    if contract is None:
        contract = ApiContract(
            service_id=service_id,
            path_template=path_template,
            http_method=http_method.upper(),
            status_code_class=status_code_class,
        )
        session.add(contract)
        await session.flush()
    return contract


async def _upsert_consumer(
    session: AsyncSession, *, contract_id, consumer_service_id, auto_discovered: bool
) -> None:
    result = await session.execute(
        select(ContractConsumer).where(
            ContractConsumer.contract_id == contract_id,
            ContractConsumer.consumer_service_id == consumer_service_id,
        )
    )
    row = result.scalar_one_or_none()
    now = datetime.now(UTC)
    if row is None:
        session.add(
            ContractConsumer(
                contract_id=contract_id,
                consumer_service_id=consumer_service_id,
                auto_discovered=auto_discovered,
                last_seen_at=now,
            )
        )
    else:
        row.last_seen_at = now


@router.post("/ingest", response_model=IngestResponse)
@limiter.limit("600/minute")
async def ingest_sample(
    request: Request,
    body: IngestSampleRequest,
    principal: Principal = Depends(get_current_principal),
    session: AsyncSession = Depends(get_db),
) -> IngestResponse:
    service = await _get_or_create_service(session, org_id=principal.org_id, name=body.service_name)

    status_code_class = f"{body.status_code // 100}xx"
    contract = await _get_or_create_contract(
        session,
        service_id=service.id,
        path_template=body.path_template,
        http_method=body.http_method,
        status_code_class=status_code_class,
    )

    if body.consumer_service_name and body.consumer_service_name != body.service_name:
        consumer_service = await _get_or_create_service(
            session, org_id=principal.org_id, name=body.consumer_service_name
        )
        await _upsert_consumer(
            session,
            contract_id=contract.id,
            consumer_service_id=consumer_service.id,
            auto_discovered=True,
        )

    scrubbed_request = scrub_json(body.request_body)
    scrubbed_response = scrub_json(body.response_body)

    session.add(
        TrafficSample(
            org_id=principal.org_id,
            service_id=service.id,
            path_template=body.path_template,
            http_method=body.http_method.upper(),
            status_code=body.status_code,
            status_code_class=status_code_class,
            request_body_encrypted=encrypt_json(scrubbed_request),
            response_body_encrypted=encrypt_json(scrubbed_response),
            consumer_service_name=body.consumer_service_name,
        )
    )
    await session.commit()
    return IngestResponse(accepted=True)
