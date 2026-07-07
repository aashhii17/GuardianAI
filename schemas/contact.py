from pydantic import BaseModel
from typing import Optional

class ContactBase(BaseModel):
    name: str
    phone: str

class ContactCreate(ContactBase):
    pass

class ContactUpdate(ContactBase):
    name: Optional[str] = None
    phone: Optional[str] = None

class ContactInDB(ContactBase):
    id: int
    user_id: Optional[int] = None

class Contact(ContactInDB):
    pass
