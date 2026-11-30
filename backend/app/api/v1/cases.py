from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user_optional
from app.database.session import get_db
from app.models.user import User
from app.schemas.case import CaseCreate, CaseNoteCreate, CaseNoteOut, CaseOut, CaseUpdate
from app.services.case_service import case_service

router = APIRouter(prefix="/cases", tags=["Cases"])

@router.get("", response_model=List[CaseOut])
def get_cases(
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

@router.get("/{case_id}", response_model=CaseOut)
def get_case(
    case_id: str,
    db: Session = Depends(get_db),
):
    return case_service.get_case_by_id(db, case_id)

@router.post("", response_model=CaseOut, status_code=status.HTTP_201_CREATED)
def create_case(
    data: CaseCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    analyst_name = current_user.full_name if current_user else data.analyst
    return case_service.create_case(db, data, current_analyst=analyst_name)

@router.patch("/{case_id}", response_model=CaseOut)
def update_case(
    case_id: str,
    data: CaseUpdate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    analyst_name = current_user.full_name if current_user else "Analyst"
    return case_service.update_case(db, case_id, data, current_analyst=analyst_name)

@router.post("/{case_id}/notes", response_model=CaseNoteOut)
def add_case_note(
    case_id: str,
    data: CaseNoteCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    analyst_name = current_user.full_name if current_user else data.analyst or "Analyst"
    return case_service.add_note(db, case_id, data, current_analyst=analyst_name)

@router.get("/{case_id}/notes", response_model=List[str])
def get_case_notes(
    case_id: str,
    db: Session = Depends(get_db),
):
    return case_service.get_notes(db, case_id)

@router.get("/notes/all", response_model=Dict[str, List[str]])
def get_all_notes(db: Session = Depends(get_db)):
    return case_service.get_all_notes_grouped(db)
