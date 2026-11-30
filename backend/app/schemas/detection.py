from typing import Any, Dict, List, Optional
from pydantic import BaseModel

class DetectionOut(BaseModel):
    name: str
    description: str
    conditions: List[str]
    severity: str
    score: int
    transactionId: str
    time: str
    rationale: str

    class Config:
        from_attributes = True

class RuleOut(BaseModel):
    id: str
    name: str
    category: str
    description: str
    severity: str
    weight: int
    is_active: bool
    parameters: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True

class MonitoringRunResult(BaseModel):
    transactions_evaluated: int
    anomalies_detected: int
    alerts_created: int
    status: str = "Completed"
