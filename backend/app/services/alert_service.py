from datetime import datetime, timezone
import json
from typing import List, Optional
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.alert import Alert
from app.models.case import CaseNote
from app.schemas.alert import AlertOut, AlertUpdate
from app.services.audit_service import audit_service

class AlertService:
    @staticmethod
    def get_alerts(
        db: Session,
        severity: Optional[str] = None,
        status: Optional[str] = None,
        analyst: Optional[str] = None,
        search: Optional[str] = None,
        limit: int = 100,
    ) -> List[AlertOut]:
        query = db.query(Alert).order_by(Alert.created_at.desc())

        if severity and severity != "All priorities":
            query = query.filter(Alert.severity == severity)
        if status and status != "All statuses":
            query = query.filter(Alert.status == status)
        if analyst and analyst != "All analysts":
            query = query.filter(Alert.analyst == analyst)
        if search:
            term = f"%{search}%"
            query = query.filter(
                (Alert.id.ilike(term))
                | (Alert.transaction_id.ilike(term))
                | (Alert.customer.ilike(term))
                | (Alert.rule.ilike(term))
                | (Alert.analyst.ilike(term))
            )

        alerts = query.limit(limit).all()
        return [
            AlertOut(
                id=a.id,
                transactionId=a.transaction_id,
                customer=a.customer,
                rule=a.rule,
                risk=a.risk,
                severity=a.severity,
                analyst=a.analyst,
                status=a.status,
                time=a.time,
                rationale=a.rationale,
            )
            for a in alerts
        ]

    @staticmethod
    def get_alert_by_id(db: Session, alert_id: str) -> AlertOut:
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            raise HTTPException(status_code=404, detail=f"Alert {alert_id} not found")
        return AlertOut(
            id=alert.id,
            transactionId=alert.transaction_id,
            customer=alert.customer,
            rule=alert.rule,
            risk=alert.risk,
            severity=alert.severity,
            analyst=alert.analyst,
            status=alert.status,
            time=alert.time,
            rationale=alert.rationale,
        )

    @staticmethod
    def update_alert(
        db: Session,
        alert_id: str,
        update_data: AlertUpdate,
        current_analyst: str = "Analyst",
    ) -> AlertOut:
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            raise HTTPException(status_code=404, detail=f"Alert {alert_id} not found")

        changes = []
        if update_data.status and update_data.status != alert.status:
            old_status = alert.status
            alert.status = update_data.status
            changes.append(f"status from '{old_status}' to '{update_data.status}'")
            action_name = "Escalated alert" if update_data.status == "Escalated" else "Reviewed alert" if update_data.status == "Resolved" else "Updated alert status"
            audit_service.log_event(
                db,
                analyst=current_analyst,
                action=action_name,
                resource=alert.id,
                description=f"Changed alert {alert.id} {changes[-1]}.",
            )

        if update_data.analyst and update_data.analyst != alert.analyst:
            old_analyst = alert.analyst
            alert.analyst = update_data.analyst
            changes.append(f"analyst from '{old_analyst}' to '{update_data.analyst}'")
            audit_service.log_event(
                db,
                analyst=current_analyst,
                action="Assigned alert",
                resource=alert.id,
                description=f"Assigned alert {alert.id} to {update_data.analyst}.",
            )

        alert.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(alert)

        return AlertOut(
            id=alert.id,
            transactionId=alert.transaction_id,
            customer=alert.customer,
            rule=alert.rule,
            risk=alert.risk,
            severity=alert.severity,
            analyst=alert.analyst,
            status=alert.status,
            time=alert.time,
            rationale=alert.rationale,
        )

    @staticmethod
    def add_note(db: Session, alert_id: str, note_text: str, analyst_name: str = "Analyst"):
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            raise HTTPException(status_code=404, detail=f"Alert {alert_id} not found")

        audit_service.log_event(
            db,
            analyst=analyst_name,
            action="Added alert note",
            resource=alert.id,
            description=f"Added analyst observation: {note_text[:100]}",
        )
        return {"success": True, "alert_id": alert_id, "note": note_text}

alert_service = AlertService()
