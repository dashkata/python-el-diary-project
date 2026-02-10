from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import DB, get_current_user
from app.enums import Role
from app.models.audit_log import AuditLog
from app.models.user.user import User
from app.schemas.audit import AuditLogResponse


router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("/", response_model=list[AuditLogResponse])
def get_audit_logs(
    db: DB,
    current_user: User = Depends(get_current_user),
    user_id: str | None = None,
    entity_type: str | None = None,
    limit: int = 100,
):
    if current_user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Admin only")

    query = db.query(AuditLog)

    if user_id:
        query = query.filter(AuditLog.user_id == UUID(user_id))
    if entity_type:
        query = query.filter(AuditLog.entity_type == entity_type)

    return query.order_by(AuditLog.created_at.desc()).limit(limit).all()
