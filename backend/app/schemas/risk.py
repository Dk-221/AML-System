from typing import List, Optional
from pydantic import BaseModel

class RiskBand(BaseModel):
    label: str
    value: int
    color: str

class RiskOverviewOut(BaseModel):
    portfolio_exposure: str
    high_risk_customers: str
    risk_score_change: str
    pending_reviews: str

class CustomerRiskOut(BaseModel):
    customer_id: str
    risk_score: int
    risk_level: str
    activity_score: int
    geographic_score: int
    profile_score: int
    explanation: str
