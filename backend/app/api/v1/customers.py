from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.schemas.customer import CustomerCreate, CustomerDetailOut, CustomerOut
from app.services.customer_service import customer_service

router = APIRouter(prefix="/customers", tags=["Customers"])

@router.get("", response_model=List[CustomerOut])
def get_customers(
    search: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    return customer_service.get_customers(
        db=db,
        search=search,
        category=category,
        status=status,
        limit=limit,
    )

@router.get("/{customer_id}", response_model=CustomerDetailOut)
def get_customer(
    customer_id: str,
    db: Session = Depends(get_db),
):
    return customer_service.get_customer_by_id(db, customer_id)

@router.post("", response_model=CustomerOut, status_code=status.HTTP_201_CREATED)
def create_customer(
    data: CustomerCreate,
    db: Session = Depends(get_db),
):
    return customer_service.create_customer(db, data)
