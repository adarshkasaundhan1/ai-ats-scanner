from sqlalchemy import Column, Integer, Float, Text, DateTime
from datetime import datetime
from database import Base

class ScanRecord(Base):
    __tablename__ = "scan_history"

    id = Column(Integer, primary_key=True, index=True)
    match_score = Column(Float, nullable=False)
    job_description = Column(Text, nullable=False)
    missing_keywords = Column(Text, nullable=False)  # Stored as comma-separated values
    improvement_plan = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)