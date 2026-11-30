from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user_optional
from app.database.session import get_db
from app.models.user import User
from app.schemas.screening import ScreeningMatchOut, ScreeningRequest
from app.services.screening_service import screening_service

router = APIRouter(prefix="/screening", tags=["Sanctions Screening"])

@router.get("", response_model=List[ScreeningMatchOut])
def search_screening(
    query: Optional[str] = None,
    type: Optional[str] = Query(None, alias="type"),
    country: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    return screening_service.search_screening(
        db=db,
        query=query,
        kind=type,
        country=country,
        limit=limit,
    )

@router.post("", response_model=List[ScreeningMatchOut], status_code=status.HTTP_200_OK)
def screen_entity(
    data: ScreeningRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    analyst_name = current_user.full_name if current_user else "Analyst"
    return screening_service.screen_entity(db, data, current_analyst=analyst_name)
