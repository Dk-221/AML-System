from typing import List, Optional
from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile, status
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user_optional
from app.database.session import get_db
from app.models.user import User
from app.schemas.transaction import TransactionCreate, TransactionImportResult, TransactionOut
from app.services.transaction_service import transaction_service

router = APIRouter(prefix="/transactions", tags=["Transactions"])

@router.get("", response_model=List[TransactionOut])
def get_transactions(
    search: Optional[str] = None,
    country: Optional[str] = None,
    risk_level: Optional[str] = Query(None, alias="risk"),
    min_amount: Optional[float] = None,
    max_amount: Optional[float] = None,
    customer_id: Optional[str] = None,
    sort_by: str = "risk",
    order: str = "desc",
    page: int = 1,
    limit: int = 200,
    db: Session = Depends(get_db),
):
    return transaction_service.get_transactions(
        db=db,
        search=search,
        country=country,
        risk_level=risk_level,
        min_amount=min_amount,
        max_amount=max_amount,
        customer_id=customer_id,
        sort_by=sort_by,
        order=order,
        page=page,
        limit=limit,
    )

@router.get("/{transaction_id}", response_model=TransactionOut)
def get_transaction(
    transaction_id: str,
    db: Session = Depends(get_db),
):
    return transaction_service.get_transaction_by_id(db, transaction_id)

@router.post("", response_model=TransactionOut, status_code=status.HTTP_201_CREATED)
def create_transaction(
    data: TransactionCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    analyst_name = current_user.full_name if current_user else "System"
    return transaction_service.create_transaction(db, data, current_analyst=analyst_name)

@router.post("/import", response_model=TransactionImportResult)
async def import_transactions(
    request: Request,
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    analyst_name = current_user.full_name if current_user else "Analyst"
    csv_content = ""

    if file:
        content_bytes = await file.read()
        csv_content = content_bytes.decode("utf-8", errors="ignore")
    else:
        # Check raw body
        body = await request.body()
        csv_content = body.decode("utf-8", errors="ignore")

    if not csv_content.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="CSV content or file upload is required.",
        )

    return transaction_service.import_csv(db, csv_content, current_analyst=analyst_name)
