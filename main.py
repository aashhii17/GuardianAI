from fastapi import FastAPI, Depends, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from app.api.routers import items
from app.db.session import get_db
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.contact import Contact as ContactModel
from app.models.alert import Alert as AlertModel
from app.schemas.user import UserCreate
from app.schemas.contact import ContactCreate, Contact
from app.schemas.alert import AlertCreate, Alert
from app.core.security import get_password_hash
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Panic Button Women Safety App API")

# CORS for web frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# app.include_router(items.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to Panic Button Women Safety App API!"}

# Safety-specific routes
from pydantic import BaseModel
from typing import List
import json

ai_status = True

class PanicAlert(BaseModel):
    location: str

@app.post("/register")
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    hashed_password = get_password_hash(user.password)
    db_user = User(username=user.username, email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return {"message": "User registered successfully"}

@app.post("/panic")
def trigger_panic(alert: PanicAlert, db: Session = Depends(get_db)):
    from app.services.user_service import SafetyService
    service = SafetyService()
    # For now, get all contacts (in production, associate with user)
    contacts = db.query(ContactModel).all()
    contact_list = [{"name": c.name, "phone": c.phone} for c in contacts]
    result = service.send_panic_sms(contact_list, alert.location)
    # Save alert to DB
    db_alert = AlertModel(type="panic", location=alert.location, results=json.dumps(result['results']))
    db.add(db_alert)
    db.commit()
    return result

@app.get("/contacts", response_model=List[Contact])
def get_contacts(db: Session = Depends(get_db)):
    # For now, return all contacts (in production, filter by user)
    return db.query(ContactModel).all()

@app.post("/contacts")
def add_contact(contact: ContactCreate, db: Session = Depends(get_db)):
    # For now, no user association
    db_contact = ContactModel(name=contact.name, phone=contact.phone)
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return {"status": "Contact added"}

@app.delete("/contacts/{contact_id}")
def delete_contact(contact_id: int, db: Session = Depends(get_db)):
    db_contact = db.query(ContactModel).filter(ContactModel.id == contact_id).first()
    if not db_contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    db.delete(db_contact)
    db.commit()
    return {"status": "Contact deleted"}


@app.post("/ai-status")
def set_ai_status(status: bool = Body(...)):
    global ai_status
    ai_status = status
    return {"status": f"AI monitoring {'enabled' if status else 'disabled'}"}

@app.get("/ai-status")
def get_ai_status():
    return {"ai_enabled": ai_status}

@app.get("/alert-history")
def get_alert_history(db: Session = Depends(get_db)):
    alerts = db.query(AlertModel).all()
    return [{"type": a.type, "location": a.location, "timestamp": a.timestamp.isoformat(), "results": json.loads(a.results) if a.results else []} for a in alerts]

@app.get("/risk-zones")
def get_risk_zones():
    # Mock risk zones (in production, use real crime data API)
    return [
        {"lat": 22.7196, "lng": 75.8577, "radius": 1000},  # Indore example
        {"lat": 22.7244, "lng": 75.8839, "radius": 500}   # Another area
    ]
