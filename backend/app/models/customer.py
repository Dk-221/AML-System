from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from app.database.session import Base

class Customer(Base):
    __tablename__ = "customers"

    id = Column(String(32), primary_key=True, index=True)  # e.g., CUS-00814
    name = Column(String(255), nullable=False, index=True)
    account_type = Column(String(100), nullable=False, default="Individual · Standard")
    country = Column(String(100), nullable=False, index=True)
    risk_score = Column(Integer, nullable=False, default=20)
    risk_category = Column(String(50), nullable=False, default="Standard")  # Critical, High, Medium, Low, Standard
    status = Column(String(50), nullable=False, default="Active")  # Active, Restricted, Under review
    joined_date = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    accounts = relationship("BankAccount", back_populates="customer", cascade="all, delete-orphan")
    sent_transactions = relationship("Transaction", foreign_keys="Transaction.sender_id", back_populates="sender_customer")
    alerts = relationship("Alert", back_populates="customer_rel")
    cases = relationship("Case", back_populates="customer_rel")


class BankAccount(Base):
    __tablename__ = "bank_accounts"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(String(32), ForeignKey("customers.id", ondelete="CASCADE"), nullable=False, index=True)
    account_number = Column(String(50), unique=True, nullable=False, index=True)
    account_type = Column(String(50), nullable=False, default="Checking")
    currency = Column(String(10), nullable=False, default="USD")
    balance = Column(Float, nullable=False, default=0.0)
    status = Column(String(50), nullable=False, default="Active")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    customer = relationship("Customer", back_populates="accounts")
