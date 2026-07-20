from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from contractmesh.core.models import AuditLog


async def record_audit_event(
    session: AsyncSession,
    *,
    org_id,
    actor_type: str,
    actor_id,
    action: str,
    resource_type: str,
    resource_id: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> None:
    session.add(
        AuditLog(
            org_id=org_id,
            actor_type=actor_type,
            actor_id=actor_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            audit_metadata=metadata or {},
        )
    )
    await session.commit()
