from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from app.database.session import Base

class Case(Base):
    __tablename__ = "cases"

    id = Column(String(32), primary_key=True, index=True)  # e.g. CAS-2026-00847
    title = Column(String(255), nullable=False)
    priority = Column(String(20), nullable=False, default="High")  # Critical, High, Medium, Low
    category = Column(String(100), nullable=False, default="Analyst review")
    analyst = Column(String(100), nullable=False, default="M. Chen")
    created = Column(String(50), nullable=False)  # formatted date string matching frontend: "Nov 27, 2026"
    due = Column(String(50), nullable=False)      # formatted date string matching frontend: "Nov 30, 2026"
    status = Column(String(50), nullable=False, default="Open")  # Open, In progress, Escalated, Resolved, Closed
    customer = Column(String(255), nullable=False)
    customer_id = Column(String(32), ForeignKey("customers.id", ondelete="SET NULL"), nullable=True, index=True)
    transaction = Column(String(50), nullable=False, default="—")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    customer_rel = relationship("Customer", back_populates="cases")
    notes = relationship("CaseNote", back_populates="case_rel", cascade="all, delete-orphan", order_by="CaseNote.created_at.asc()")
    evidence = relationship("EvidenceMetadata", back_populates="case_rel", cascade="all, delete-orphan")


class CaseNote(Base):
    __tablename__ = "case_notes"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String(32), ForeignKey("cases.id", ondelete="CASCADE"), nullable=False, index=True)
    analyst = Column(String(100), nullable=False, default="Analyst")
    note = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    case_rel = relationship("Case", back_populates="notes")


class EvidenceMetadata(Base):
    __tablename__ = "evidence_metadata"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String(32), ForeignKey("cases.id", ondelete="CASCADE"), nullable=False, index=True)
    file_name = Column(String(255), nullable=False)
    file_type = Column(String(100), nullable=False, default="application/pdf")
    file_size = Column(Integer, nullable=False, default=0)
    description = Column(Text, nullable=True)
    uploaded_by = Column(String(100), nullable=False, default="Analyst")
    uploaded_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    case_rel = relationship("Case", back_populates="evidence")
