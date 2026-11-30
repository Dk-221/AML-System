from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Body, Depends, Query, Request, status
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user_optional
from app.database.session import get_db
from app.models.user import User
from app.schemas.audit import AuditEventOut
from app.services.audit_service import audit_service

router = APIRouter(tags=["Audit Logs"])

@router.get("/audit-logs", response_model=List[AuditEventOut])
def get_audit_logs(
    search: Optional[str] = None,
    action: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    return audit_service.get_logs(db, search=search, action=action, limit=limit)

@router.post("/audit-logs", response_model=AuditEventOut, status_code=status.HTTP_201_CREATED)
def create_audit_log(
    payload: Dict[str, Any] = Body(...),
    request: Request = None,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    analyst = payload.get("analyst") or (current_user.full_name if current_user else "Analyst")
    action = payload.get("action", "General action")
    resource = payload.get("resource", "System")
    description = payload.get("description", "")
    ip = request.client.host if request and request.client else None

    entry = audit_service.log_event(
        db,
        analyst=analyst,
        action=action,
        resource=resource,
        description=description,
        ip_address=ip,
    )
    return AuditEventOut(
        analyst=entry.analyst,
        action=entry.action,
        resource=entry.resource,
        time=entry.time,
        description=entry.description,
    )
