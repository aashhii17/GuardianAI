import requests
import os
from twilio.rest import Client

class SafetyService:
    def __init__(self):
        self.twilio_sid = os.getenv('TWILIO_ACCOUNT_SID')
        self.twilio_auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        self.twilio_phone = os.getenv('TWILIO_PHONE_NUMBER')
        
        # Initialize twilio client if configuration variables exist
        if self.twilio_sid and self.twilio_auth_token:
            self.twilio_client = Client(self.twilio_sid, self.twilio_auth_token)
        else:
            self.twilio_client = None

    # Safety-specific methods
    def send_panic_sms(self, contacts: list, location: str) -> dict:
        message = f"EMERGENCY ALERT! Location coordinates: {location}. Please help! View location on Google Maps: https://www.google.com/maps?q={location}"
        results = []
        
        for contact in contacts:
            phone = contact['phone']
            name = contact['name']
            
            # Use Twilio if credentials are provided
            if self.twilio_client and self.twilio_phone:
                # 1. Dispatch real SMS via Twilio
                try:
                    msg = self.twilio_client.messages.create(
                        body=message,
                        from_=self.twilio_phone,
                        to=phone
                    )
                    results.append({'name': name, 'type': 'SMS', 'service': 'Twilio', 'success': True, 'sid': msg.sid})
                    print(f"Twilio SMS sent to {name}: {msg.sid}")
                except Exception as e:
                    results.append({'name': name, 'type': 'SMS', 'service': 'Twilio', 'success': False, 'error': str(e)})
                    print(f"Twilio SMS failed to {name}: {e}")
                
                # 2. Dispatch real voice call alert via Twilio
                try:
                    # Provide voice response XML detailing emergency message
                    twiml = f"<Response><Say voice='alice'>Emergency! This is a panic alert from {name}. They need your help immediately. Their location coordinates are {location}. Please check your messages for the map link.</Say></Response>"
                    call = self.twilio_client.calls.create(
                        twiml=twiml,
                        from_=self.twilio_phone,
                        to=phone
                    )
                    results.append({'name': name, 'type': 'Call', 'service': 'Twilio', 'success': True, 'sid': call.sid})
                    print(f"Twilio Voice Call initiated to {name}: {call.sid}")
                except Exception as e:
                    results.append({'name': name, 'type': 'Call', 'service': 'Twilio', 'success': False, 'error': str(e)})
                    print(f"Twilio Voice Call failed to {name}: {e}")
            
            # Fallback to Textbelt if Twilio credentials are not set
            else:
                try:
                    resp = requests.post('https://textbelt.com/text', {
                        'phone': phone,
                        'message': message,
                        'key': os.getenv('TEXTBELT_API_KEY', 'textbelt')  # Free key (1 SMS/day)
                    })
                    data = resp.json()
                    success = data.get('success', False)
                    results.append({'name': name, 'type': 'SMS', 'service': 'Textbelt', 'success': success, 'error': data.get('error')})
                    if not success:
                        print(f"Failed to send Textbelt SMS to {name}: {data}")
                except Exception as e:
                    results.append({'name': name, 'type': 'SMS', 'service': 'Textbelt', 'success': False, 'error': str(e)})
                    print(f"Error sending SMS via Textbelt: {e}")
                    
        return {'message': 'Panic alerts processed', 'results': results}

    def get_location_details(self, lat: float, lng: float) -> str:
        # Use ipstack API for reverse geocoding (free tier, but batch not supported, so use standard lookup)
        api_key = os.getenv('IPSTACK_API_KEY', 'c390a28da6e6a78d12026e94dba69d93')
        try:
            # Note: ipstack free tier doesn't support lat/lng directly, use IP-based or switch to Google Maps
            # For demo, fallback to coordinates or use Google Maps if available
            google_key = os.getenv('GOOGLE_MAPS_API_KEY')
            if google_key:
                url = f"https://maps.googleapis.com/maps/api/geocode/json?latlng={lat},{lng}&key={google_key}"
                resp = requests.get(url)
                data = resp.json()
                if data['results']:
                    return data['results'][0]['formatted_address']
            return f"{lat}, {lng}"
        except Exception as e:
            print(f"Error getting location details: {e}")
            return f"{lat}, {lng}"
