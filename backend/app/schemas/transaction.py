from typing import List, Optional
from pydantic import BaseModel, Field

class TransactionCreate(BaseModel):
    sender: str
    senderId: Optional[str] = Field(None, alias="sender_id")
    receiver: str
    receiverId: Optional[str] = Field(None, alias="receiver_id")
    senderAccount: Optional[str] = Field(None, alias="sender_account")
    receiverAccount: Optional[str] = Field(None, alias="receiver_account")
    amount: float = Field(..., gt=0)
    currency: str = "USD"
    type: str = "Wire transfer"
    country: str = "United States"

    class Config:
        populate_by_name = True

class TransactionOut(BaseModel):
    id: str
    sender: str
    senderId: str
    receiver: str
    receiverId: str
    amount: float
    currency: str
    type: str
    country: str
    risk: int
    status: str
    time: str
    rule: str

    class Config:
        from_attributes = True

class TransactionImportResult(BaseModel):
    imported_count: int
    failed_count: int
    alerts_generated: int
    errors: List[str] = []
