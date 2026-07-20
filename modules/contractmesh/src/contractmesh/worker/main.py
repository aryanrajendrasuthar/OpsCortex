"""ContractMesh inference worker.

Claims batches of pending TrafficSample rows (Postgres outbox pattern, see
docs/adr/0004), regenerates the endpoint's JSON Schema over a sliding window
of recently processed samples, classifies any change against the previous
version, and records violations. Wakes promptly via LISTEN/NOTIFY with a
periodic poll fallback. Runs as a separate process from the API — see
docs/adr/0002 for why.
"""

import asyncio
import logging
from datetime import UTC, datetime, timedelta

import asyncpg
from sqlalchemy import delete, func, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from contractmesh.core.config import get_settings
from contractmesh.core.db import get_session_factory
from contractmesh.core.inference.classifier import classify
from contractmesh.core.inference.generalizer import generalize_endpoint, schema_hash
from contractmesh.core.inference.llm_enrichment import enrich_violations
from contractmesh.core.models import (
    ApiContract,
    ApiContractVersion,
    ContractConsumer,
    TrafficSample,
    TrafficSampleStatus,
    Violation,
)
from contractmesh.core.security.crypto import FieldEncryptionError, decrypt_json

logger = logging.getLogger(__name__)

POLL_INTERVAL_SECONDS = 5
MAX_ATTEMPTS = 3
NOTIFY_CHANNEL = "contractmesh_ingest"


async def _claim_batch(session: AsyncSession, window: int) -> list[TrafficSample]:
    """Find one pending endpoint group and claim up to `window` of its rows."""
    peek = await session.execute(
        select(
            TrafficSample.service_id, TrafficSample.path_template,
            TrafficSample.http_method, TrafficSample.status_code_class,
        )
        .where(TrafficSample.status == TrafficSampleStatus.pending)
        .limit(1)
    )
    key = peek.first()
    if key is None:
        return []
    service_id, path_template, http_method, status_code_class = key

    claim_ids_subq = (
        select(TrafficSample.id)
        .where(
            TrafficSample.status == TrafficSampleStatus.pending,
            TrafficSample.service_id == service_id,
            TrafficSample.path_template == path_template,
            TrafficSample.http_method == http_method,
            TrafficSample.status_code_class == status_code_class,
        )
        .order_by(TrafficSample.received_at)
        .limit(window)
        .with_for_update(skip_locked=True)
    )
    result = await session.execute(
        update(TrafficSample)
        .where(TrafficSample.id.in_(claim_ids_subq))
        .values(status=TrafficSampleStatus.processing, claimed_at=func.now())
        .returning(TrafficSample)
    )
    samples = list(result.scalars().all())
    await session.commit()
    return samples


async def _get_or_create_contract(session: AsyncSession, sample: TrafficSample) -> ApiContract:
    result = await session.execute(
        select(ApiContract).where(
            ApiContract.service_id == sample.service_id,
            ApiContract.path_template == sample.path_template,
            ApiContract.http_method == sample.http_method,
            ApiContract.status_code_class == sample.status_code_class,
        )
    )
    contract = result.scalar_one_or_none()
    if contract is None:
        contract = ApiContract(
            service_id=sample.service_id,
            path_template=sample.path_template,
            http_method=sample.http_method,
            status_code_class=sample.status_code_class,
        )
        session.add(contract)
        await session.flush()
    return contract


async def _record_violations(
    session: AsyncSession,
    *,
    contract: ApiContract,
    from_version_id,
    to_version_id,
    changes: list,
    settings,
) -> None:
    consumers_result = await session.execute(
        select(ContractConsumer.consumer_service_id).where(
            ContractConsumer.contract_id == contract.id
        )
    )
    consumer_ids: list = [row[0] for row in consumers_result.all()] or [None]

    explanations = {}
    if settings.anthropic_api_key:
        explanations = await enrich_violations(changes, api_key=settings.anthropic_api_key)

    for change in changes:
        for consumer_id in consumer_ids:
            stmt = (
                pg_insert(Violation)
                .values(
                    contract_id=contract.id,
                    from_version_id=from_version_id,
                    to_version_id=to_version_id,
                    consumer_service_id=consumer_id,
                    severity=change.severity,
                    field_path=change.field_path,
                    description=change.description,
                    llm_explanation=explanations.get(change.field_path),
                )
                .on_conflict_do_nothing(
                    index_elements=["contract_id", "to_version_id", "consumer_service_id", "field_path"]
                )
            )
            await session.execute(stmt)
    await session.commit()


async def _process_endpoint(session: AsyncSession, sample_key: TrafficSample, settings) -> None:
    contract = await _get_or_create_contract(session, sample_key)

    window_result = await session.execute(
        select(TrafficSample)
        .where(
            TrafficSample.service_id == sample_key.service_id,
            TrafficSample.path_template == sample_key.path_template,
            TrafficSample.http_method == sample_key.http_method,
            TrafficSample.status_code_class == sample_key.status_code_class,
            TrafficSample.status == TrafficSampleStatus.processed,
        )
        .order_by(TrafficSample.received_at.desc())
        .limit(settings.contractmesh_inference_window)
    )
    window_samples = list(window_result.scalars().all())

    if len(window_samples) < settings.contractmesh_min_samples_for_inference:
        return

    request_bodies, response_bodies = [], []
    for s in window_samples:
        try:
            request_bodies.append(decrypt_json(s.request_body_encrypted))
            response_bodies.append(decrypt_json(s.response_body_encrypted))
        except FieldEncryptionError:
            logger.warning("failed to decrypt traffic sample %s; skipping from window", s.id)

    new_schema = generalize_endpoint(request_bodies, response_bodies)
    new_hash = schema_hash(new_schema)

    current_version = None
    if contract.current_version_id:
        result = await session.execute(
            select(ApiContractVersion).where(ApiContractVersion.id == contract.current_version_id)
        )
        current_version = result.scalar_one_or_none()

    if current_version is not None and current_version.schema_hash == new_hash:
        return  # no change; don't write a redundant version

    next_version_number = (current_version.version_number + 1) if current_version else 1
    new_version = ApiContractVersion(
        contract_id=contract.id,
        version_number=next_version_number,
        json_schema=new_schema,
        schema_hash=new_hash,
        sample_count=len(window_samples),
        is_baseline=current_version is None,
    )
    session.add(new_version)
    await session.flush()

    if current_version is not None:
        changes = classify(
            current_version.json_schema,
            new_schema,
            strict_nullability=settings.contractmesh_strict_nullability,
        )
        if changes:
            await _record_violations(
                session,
                contract=contract,
                from_version_id=current_version.id,
                to_version_id=new_version.id,
                changes=changes,
                settings=settings,
            )

    contract.current_version_id = new_version.id
    await session.commit()


async def _purge_old_samples(session: AsyncSession, retention_hours: int) -> None:
    cutoff = datetime.now(UTC) - timedelta(hours=retention_hours)
    await session.execute(
        delete(TrafficSample).where(
            TrafficSample.status == TrafficSampleStatus.processed,
            TrafficSample.processed_at < cutoff,
        )
    )
    await session.commit()


async def run_once(settings) -> bool:
    """Claims and processes one batch. Returns True if a batch was processed."""
    session_factory = get_session_factory()
    async with session_factory() as session:
        samples = await _claim_batch(session, settings.contractmesh_inference_window)
        if not samples:
            return False

        now = datetime.now(UTC)
        for s in samples:
            s.status = TrafficSampleStatus.processed
            s.processed_at = now
            s.attempts += 1
        await session.commit()

        await _process_endpoint(session, samples[0], settings)
        return True


async def _listen_for_notifications(dsn: str, wake_event: asyncio.Event) -> None:
    def _on_notify(*_args) -> None:
        wake_event.set()

    conn = await asyncpg.connect(dsn=dsn)
    await conn.add_listener(NOTIFY_CHANNEL, _on_notify)
    try:
        while True:
            await asyncio.sleep(3600)
    finally:
        await conn.close()


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    settings = get_settings()
    wake_event = asyncio.Event()

    dsn = settings.database_url.replace("postgresql+asyncpg://", "postgresql://")
    listener_task = asyncio.create_task(_listen_for_notifications(dsn, wake_event))

    last_purge = datetime.now(UTC)
    try:
        while True:
            try:
                await asyncio.wait_for(wake_event.wait(), timeout=POLL_INTERVAL_SECONDS)
            except TimeoutError:
                pass
            wake_event.clear()

            while await run_once(settings):
                pass  # drain all pending endpoint groups before waiting again

            if datetime.now(UTC) - last_purge > timedelta(hours=1):
                session_factory = get_session_factory()
                async with session_factory() as session:
                    await _purge_old_samples(session, settings.contractmesh_sample_retention_hours)
                last_purge = datetime.now(UTC)
    finally:
        listener_task.cancel()


if __name__ == "__main__":
    asyncio.run(main())
