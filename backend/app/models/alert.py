from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from app.database.session import Base

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(String(32), primary_key=True, index=True)  # e.g. ALT-2026-04182
    transaction_id = Column(String(32), ForeignKey("transactions.id", ondelete="CASCADE"), nullable=False, index=True)
    customer = Column(String(255), nullable=False, index=True)
    customer_id = Column(String(32), ForeignKey("customers.id", ondelete="SET NULL"), nullable=True, index=True)
    rule = Column(String(255), nullable=False, index=True)
    risk = Column(Integer, nullable=False, default=0)
    severity = Column(String(20), nullable=False, default="Medium")  # Critical, High, Medium, Low
    analyst = Column(String(100), nullable=False, default="Unassigned")
    status = Column(String(50), nullable=False, default="New")  # New, In review, Escalated, Resolved
    time = Column(String(20), nullable=False)
    rationale = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    transaction_rel = relationship("Transaction", back_populates="alerts")
    customer_rel = relationship("Customer", back_populates="alerts")
