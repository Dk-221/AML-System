from pydantic import BaseModel

class AuditEventOut(BaseModel):
    analyst: str
    action: str
    resource: str
    time: str
    description: str

    class Config:
        from_attributes = True
