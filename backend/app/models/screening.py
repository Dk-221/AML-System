from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Integer, String, Text
from app.database.session import Base

class ScreeningRecord(Base):
    __tablename__ = "screening_records"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    kind = Column(String(50), nullable=False, default="Individual")  # Individual, Business
    country = Column(String(100), nullable=False, index=True)
    score = Column(Integer, nullable=False, default=70)
    source = Column(String(100), nullable=False, default="Synthetic Watchlist A")
    status = Column(String(50), nullable=False, default="Needs review")  # Needs review, Possible match, Cleared
    customer = Column(String(255), nullable=False)
    customer_id = Column(String(32), nullable=True, index=True)
    normalized_name = Column(String(255), nullable=False, index=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
