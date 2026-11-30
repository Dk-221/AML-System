from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from app.database.session import Base

class Counterparty(Base):
    __tablename__ = "counterparties"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    country = Column(String(100), nullable=False, index=True)
    entity_type = Column(String(50), nullable=False, default="Business")  # Individual, Business, Financial Institution
    is_high_risk = Column(Boolean, nullable=False, default=False)
    risk_score = Column(Integer, nullable=False, default=0)
    notes = Column(Text, nullable=True)


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(String(32), primary_key=True, index=True)  # e.g. TXN-9042187
    sender = Column(String(255), nullable=False, index=True)
    sender_id = Column(String(32), ForeignKey("customers.id", ondelete="SET NULL"), nullable=True, index=True)
    receiver = Column(String(255), nullable=False, index=True)
    receiver_id = Column(String(32), nullable=True, index=True)
    sender_account = Column(String(50), nullable=True)
    receiver_account = Column(String(50), nullable=True)
    amount = Column(Float, nullable=False, index=True)
    currency = Column(String(10), nullable=False, default="USD")
    type = Column(String(50), nullable=False, default="Wire transfer")  # e.g. International wire, Wire transfer, SWIFT transfer, ACH transfer, Card payment
    country = Column(String(100), nullable=False, index=True)
    risk = Column(Integer, nullable=False, default=0, index=True)
    status = Column(String(50), nullable=False, default="New", index=True)  # New, In review, Escalated, Resolved
    time_str = Column(String(20), nullable=True)  # e.g. "09:42:18"
    rule = Column(String(255), nullable=False, default="None")
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    sender_customer = relationship("Customer", foreign_keys=[sender_id], back_populates="sent_transactions")
    alerts = relationship("Alert", back_populates="transaction_rel", cascade="all, delete-orphan")
    detection_results = relationship("DetectionResult", back_populates="transaction_rel", cascade="all, delete-orphan")
