from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.db.base import Base

class Alert(Base):
    __tablename__ = 'alerts'

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String, index=True)  # e.g., 'panic'
    location = Column(String)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    results = Column(Text)  # JSON string of results
