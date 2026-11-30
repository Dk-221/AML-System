from typing import List, Optional
from pydantic import BaseModel, Field

class CustomerCreate(BaseModel):
    name: str
    accountType: str = Field("Individual · Standard", alias="account_type")
    country: str = "United States"
    status: str = "Active"

    class Config:
        populate_by_name = True

class CustomerOut(BaseModel):
    id: str
    name: str
    accountType: str
    country: str
    transactions: int
    risk: int
    category: str
    status: str
    alerts: int
    joined: str

    class Config:
        from_attributes = True

class BankAccountOut(BaseModel):
    id: int
    account_number: str
    account_type: str
    currency: str
    balance: float
    status: str

    class Config:
        from_attributes = True

class CustomerDetailOut(CustomerOut):
    accounts: List[BankAccountOut] = []
    activity_score: Optional[int] = None
    geographic_score: Optional[int] = None
    profile_score: Optional[int] = None
