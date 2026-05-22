from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.audit.models import AuditLog


def log_event(
    db: Session,
    *,
    action: str,
    resource_type: str,
    actor_user_id: UUID | None = None,
    company_id: UUID | None = None,
    resource_id: str | None = None,
    metadata: dict | None = None,
) -> AuditLog:
    event = AuditLog(
        action=action,
        resource_type=resource_type,
        actor_user_id=actor_user_id,
        company_id=company_id,
        resource_id=resource_id,
        metadata_json=metadata,
    )
    db.add(event)
    return event
