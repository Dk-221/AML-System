from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from app.database.session import Base

class DetectionRule(Base):
    __tablename__ = "detection_rules"

    id = Column(String(50), primary_key=True, index=True)  # e.g. RULE-STR-01
    name = Column(String(100), unique=True, nullable=False, index=True)
    category = Column(String(50), nullable=False)  # Structuring, Velocity, etc.
    description = Column(Text, nullable=False)
    severity = Column(String(20), nullable=False, default="Medium")  # Critical, High, Medium, Low
    weight = Column(Integer, nullable=False, default=20)
    is_active = Column(Boolean, nullable=False, default=True)
    parameters = Column(Text, nullable=True)  # JSON-encoded thresholds
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    results = relationship("DetectionResult", back_populates="rule_rel")


class DetectionResult(Base):
    __tablename__ = "detection_results"

    id = Column(Integer, primary_key=True, index=True)
    rule_id = Column(String(50), ForeignKey("detection_rules.id", ondelete="CASCADE"), nullable=False, index=True)
    rule_name = Column(String(100), nullable=False)
    transaction_id = Column(String(32), ForeignKey("transactions.id", ondelete="CASCADE"), nullable=False, index=True)
    severity = Column(String(20), nullable=False)
    score = Column(Integer, nullable=False)
    conditions_triggered = Column(Text, nullable=False)  # JSON list of strings
    rationale = Column(Text, nullable=False)
    time_str = Column(String(20), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    rule_rel = relationship("DetectionRule", back_populates="results")
    transaction_rel = relationship("Transaction", back_populates="detection_results")
