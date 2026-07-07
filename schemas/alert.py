from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class AlertBase(BaseModel):
    type: str
    location: str
    results: Optional[str] = None

class AlertCreate(AlertBase):
    pass

class AlertInDB(AlertBase):
    id: int
    timestamp: datetime

    class Config:
        from_attributes = True

class Alert(AlertInDB):
    pass
