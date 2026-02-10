from datetime import datetime, timezone
from uuid import UUID
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog, AuditAction


def log_action(
    db: Session,
    user_id: UUID,
    action: AuditAction,
    entity_type: str,
    entity_id: str,
    details: str | None = None,
):
    audit = AuditLog(
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id),
        details=details,
        created_at=datetime.now(timezone.utc),
    )
    db.add(audit)
