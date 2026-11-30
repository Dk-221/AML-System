from typing import List
from pydantic import BaseModel

class AnalyticsOverviewOut(BaseModel):
    total_transactions: str
    transactions_monitored: str
    suspicious_activity: str
    active_alerts: str
    open_investigations: str
    high_risk_customers: str

class VolumePoint(BaseModel):
    time: str
    volume: int
    flagged: int

class SeverityPoint(BaseModel):
    name: str
    value: int
    color: str

class GeoPoint(BaseModel):
    country: str
    code: str
    volume: int
    risk: str
