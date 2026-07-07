from fastapi import APIRouter, HTTPException
from typing import List
from pydantic import BaseModel
import requests
import os

router = APIRouter()

# In-memory storage for demonstration purposes
contacts_db = []  # List of trusted contacts
ai_enabled = True  # Global AI status
alert_history = []

class Contact(BaseModel):
    name: str
    phone: str

class PanicRequest(BaseModel):
    location: str = "Mock Location"  # In real app, get from GPS

# Safety-specific endpoints

@router.post("/panic")
def trigger_panic(panic: PanicRequest):
    # Send SMS to trusted contacts using Textbelt (free, limited)
    message = f"EMERGENCY ALERT! Location: {panic.location}. Please help!"
    for contact in contacts_db:
        try:
            resp = requests.post('https://textbelt.com/text', {
                'phone': contact.phone,
                'message': message,
                'key': os.getenv('TEXTBELT_API_KEY', 'textbelt')  # Free key, 1 SMS/day
            })
            if resp.json().get('success'):
                print(f"SMS sent to {contact.name}")
            else:
                print(f"Failed to send SMS to {contact.name}: {resp.json()}")
        except Exception as e:
            print(f"Error sending SMS: {e}")
    alert_history.append({"type": "panic", "location": panic.location, "timestamp": "now"})
    return {"message": "Panic alert sent to trusted contacts"}

@router.get("/contacts", response_model=List[Contact])
def get_contacts():
    return contacts_db

@router.post("/contacts")
def add_contact(contact: Contact):
    contacts_db.append(contact)
    return {"message": "Contact added"}

@router.get("/ai-status")
def get_ai_status():
    return {"ai_enabled": ai_enabled}

@router.post("/ai-status")
def toggle_ai(enabled: bool):
    global ai_enabled
    ai_enabled = enabled
    return {"message": f"AI {'enabled' if enabled else 'disabled'}"}

@router.get("/alert-history")
def get_alert_history():
    return alert_history

@router.get("/risk-zones")
def get_risk_zones():
    # Hardcoded high-risk zones for demo (e.g., based on crime data)
    return [
        {"lat": 22.7196, "lng": 75.8577, "radius": 1000, "name": "Indore Downtown"},
        {"lat": 22.7244, "lng": 75.8839, "radius": 500, "name": "Palasia Area"}
    ]
