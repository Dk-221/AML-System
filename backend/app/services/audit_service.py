from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.audit import AuditLog
from app.schemas.audit import AuditEventOut

class AuditService:
    @staticmethod
    def log_event(
        db: Session,
        analyst: str,
        action: str,
        resource: str,
        description: str,
        ip_address: Optional[str] = None,
    ) -> AuditLog:
        now = datetime.now(timezone.utc)
        time_str = now.strftime("%H:%M:%S")
        entry = AuditLog(
            analyst=analyst or "System",
            action=action,
            resource=resource,
            time=time_str,
            description=description,
            ip_address=ip_address,
            created_at=now,
        )
        db.add(entry)
        db.commit()
        db.refresh(entry)
        return entry

    @staticmethod
    def get_logs(
        db: Session,
        search: Optional[str] = None,
        action: Optional[str] = None,
        limit: int = 100,
    ) -> List[AuditEventOut]:
        query = db.query(AuditLog).order_by(AuditLog.created_at.desc())
        if action and action != "All actions":
            query = query.filter(AuditLog.action == action)
        if search:
            term = f"%{search}%"
            query = query.filter(
                (AuditLog.analyst.ilike(term))
                | (AuditLog.action.ilike(term))
                | (AuditLog.resource.ilike(term))
                | (AuditLog.description.ilike(term))
            )
        logs = query.limit(limit).all()
        return [
            AuditEventOut(
                analyst=log.analyst,
                action=log.action,
                resource=log.resource,
                time=log.time,
                description=log.description,
            )
            for log in logs
        ]

audit_service = AuditService()
