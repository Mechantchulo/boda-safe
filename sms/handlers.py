import httpx
import os
import re
from dotenv import load_dotenv

load_dotenv()

AFRICA_TALKING_API_KEY = os.getenv("AFRICA_TALKING_API_KEY")
AFRICA_TALKING_USERNAME = os.getenv("AFRICA_TALKING_USERNAME")


def parse_sms_text(text: str):
    """
    Parse incoming SMS for command pattern.
    
    Examples:
        "HELP ABC123" → ("HELP", "ABC123")
        "help abc123" → ("HELP", "ABC123")
        "random text" → (None, None)
    """
    text = text.strip().upper()
    
    # Match "HELP {ride_code}"
    match = re.match(r"HELP\s+([A-Z0-9]+)", text)
    if match:
        command = "HELP"
        ride_code = match.group(1)
        return command, ride_code
    
    return None, None


async def get_emergency_contacts(ride_code: str):
    """
    Fetch emergency contacts for a ride.
    
    TODO: Replace with actual DB lookup:
        SELECT emergency_contacts FROM trips WHERE ride_code = %s
    
    Returns list of phone numbers to notify.
    """
    # Placeholder: in real code, fetch from DB
    # For now, mock response
    emergency_contacts = ["+254700000001", "+254700000002"]
    return emergency_contacts


async def send_sms_alert(phone_numbers: list, message: str):
    """
    Send SMS via Africa's Talking bulk SMS API.
    
    Args:
        phone_numbers: List of recipient phone numbers (e.g., ["+254700000001"])
        message: SMS text content
    
    Returns:
        Response dict or error dict
    """
    
    url = "https://api.africastalking.com/version1/messaging/bulk"
    
    headers = {
        "apiKey": AFRICA_TALKING_API_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    
    payload = {
        "username": AFRICA_TALKING_USERNAME,
        "message": message,
        "phoneNumbers": phone_numbers,
        "senderId": "BodaSafe"
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, headers=headers, timeout=10)
            return {
                "status": "success" if response.status_code == 200 else "error",
                "status_code": response.status_code,
                "body": response.json() if response.status_code == 200 else response.text
            }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }


async def handle_sms(
    from_: str,
    text: str,
    date: str = None,
    id: str = None
):
    """
    Main SMS webhook handler.
    
    Receives inbound SMS from Africa's Talking:
        - from_: sender phone number
        - text: message content
        - date: timestamp
        - id: message ID
    
    Returns response dict for logging/acknowledgment.
    """
    
    # Parse SMS for command
    command, ride_code = parse_sms_text(text)
    
    if command == "HELP":
        # Get emergency contacts for this ride
        emergency_contacts = await get_emergency_contacts(ride_code)
        
        # Compose alert message
        alert_message = f"EMERGENCY: Rider {from_} on trip {ride_code} needs help!"
        
        # Send SMS to emergency contacts
        result = await send_sms_alert(emergency_contacts, alert_message)
        
        return {
            "acknowledged": True,
            "command": command,
            "ride_code": ride_code,
            "contacts_notified": len(emergency_contacts),
            "sms_result": result
        }
    
    # Unknown command
    return {
        "acknowledged": False,
        "error": "Unknown command. Send 'HELP {ride_code}' for emergency."
    }
