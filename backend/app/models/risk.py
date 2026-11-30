from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Integer, String, Text
from app.database.session import Base

class RiskAssessment(Base):
    __tablename__ = "risk_assessments"

    id = Column(Integer, primary_key=True, index=True)
    entity_type = Column(String(20), nullable=False, index=True)  # transaction, customer
    entity_id = Column(String(32), nullable=False, index=True)
    risk_score = Column(Integer, nullable=False, default=0)
    risk_level = Column(String(20), nullable=False, default="Low")  # Low, Medium, High, Critical
    triggered_rules = Column(Text, nullable=True)  # JSON list
    explanation = Column(Text, nullable=True)
    activity_score = Column(Integer, nullable=True)
    geo_score = Column(Integer, nullable=True)
    profile_score = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
