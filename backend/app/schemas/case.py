from typing import List, Optional
from pydantic import BaseModel

class CaseCreate(BaseModel):
    title: str
    customer: str
    priority: str = "High"
    analyst: str = "M. Chen"
    category: Optional[str] = "Analyst review"
    note: Optional[str] = None
    transaction: Optional[str] = "—"

class CaseUpdate(BaseModel):
    title: Optional[str] = None
    priority: Optional[str] = None
    category: Optional[str] = None
    analyst: Optional[str] = None
    status: Optional[str] = None
    due: Optional[str] = None

class CaseOut(BaseModel):
    id: str
    title: str
    priority: str
    category: str
    analyst: str
    created: str
    due: str
    status: str
    customer: str
    transaction: str

    class Config:
        from_attributes = True

class CaseNoteCreate(BaseModel):
    note: str
    analyst: Optional[str] = "Analyst"

class CaseNoteOut(BaseModel):
    id: int
    case_id: str
    analyst: str
    note: str
    created_at: str

    class Config:
        from_attributes = True
