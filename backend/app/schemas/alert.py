from typing import Optional
from pydantic import BaseModel

class AlertOut(BaseModel):
    id: str
    transactionId: str
    customer: str
    rule: str
    risk: int
    severity: str
    analyst: str
    status: str
    time: str
    rationale: str

    class Config:
        from_attributes = True

class AlertUpdate(BaseModel):
    analyst: Optional[str] = None
    status: Optional[str] = None

class AlertNoteCreate(BaseModel):
    note: str
