from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Body, Depends, status
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user_optional
from app.database.session import get_db
from app.models.user import User
from app.schemas.case import CaseCreate, CaseOut
from app.services.ai_assistant import ai_assistant
from app.services.case_service import case_service

router = APIRouter(prefix="/investigations", tags=["Investigations"])

@router.get("", response_model=List[CaseOut])
def get_investigations(
    search: Optional[str] = None,
    priority: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    return case_service.get_cases(
        db=db,
        search=search,
        priority=priority,
        status=status,
        limit=limit,
    )

@router.get("/{investigation_id}", response_model=CaseOut)
def get_investigation(
    investigation_id: str,
    db: Session = Depends(get_db),
):
    return case_service.get_case_by_id(db, investigation_id)

@router.post("", response_model=CaseOut, status_code=status.HTTP_201_CREATED)
def create_investigation(
    data: CaseCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    analyst_name = current_user.full_name if current_user else data.analyst
    return case_service.create_case(db, data, current_analyst=analyst_name)

@router.post("/assistant")
def ask_assistant(
    payload: Dict[str, Any] = Body(...),
):
    prompt = payload.get("prompt") or payload.get("text", "")
    context = payload.get("context")
    return ai_assistant.answer_query(prompt, context)
