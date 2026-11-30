from typing import Optional
from pydantic import BaseModel

class ScreeningMatchOut(BaseModel):
    name: str
    kind: str
    country: str
    score: int
    source: str
    status: str
    customer: str

    class Config:
        from_attributes = True

class ScreeningRequest(BaseModel):
    name: str
    kind: Optional[str] = "Individual"
    country: Optional[str] = "United States"
