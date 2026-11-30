from typing import List, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user_optional
from app.database.session import get_db
from app.models.user import User
from app.schemas.alert import AlertNoteCreate, AlertOut, AlertUpdate
from app.services.alert_service import alert_service

router = APIRouter(prefix="/alerts", tags=["Alerts"])

@router.get("", response_model=List[AlertOut])
def get_alerts(
    severity: Optional[str] = None,
    status: Optional[str] = None,
    analyst: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    return alert_service.get_alerts(
        db=db,
        severity=severity,
        status=status,
        analyst=analyst,
        search=search,
        limit=limit,
    )

@router.get("/{alert_id}", response_model=AlertOut)
def get_alert(
    alert_id: str,
    db: Session = Depends(get_db),
):
    return alert_service.get_alert_by_id(db, alert_id)

@router.patch("/{alert_id}", response_model=AlertOut)
def update_alert(
    alert_id: str,
    data: AlertUpdate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    analyst_name = current_user.full_name if current_user else "Maya Chen"
    return alert_service.update_alert(db, alert_id, data, current_analyst=analyst_name)

@router.post("/{alert_id}/notes")
def add_alert_note(
    alert_id: str,
    data: AlertNoteCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    analyst_name = current_user.full_name if current_user else "Maya Chen"
    return alert_service.add_note(db, alert_id, data.note, analyst_name=analyst_name)
