# Africa's Talking SMS Callback URLs (set these in your dashboard):
# Incoming Messages:      https://2d3f-41-139-168-163.ngrok-free.app/sms/incoming
# Delivery Reports:       https://2d3f-41-139-168-163.ngrok-free.app/sms/dlr
# Bulk SMS Opt Out:       https://2d3f-41-139-168-163.ngrok-free.app/sms/optout
# Subscription Notify:    https://2d3f-41-139-168-163.ngrok-free.app/sms/subscription

import httpx
import os
import re
import logging
from typing import List
from dotenv import load_dotenv
from fastapi import APIRouter, Form, Request
from fastapi.responses import JSONResponse

load_dotenv()

AFRICA_TALKING_SENDER_ID = os.getenv("AFRICA_TALKING_SENDER_ID", "BodaSafe")
AFRICA_TALKING_API_KEY = os.getenv("AFRICA_TALKING_API_KEY")
AFRICA_TALKING_USERNAME = os.getenv("AFRICA_TALKING_USERNAME")

router = APIRouter()

def parse_sms_text(text: str):
    """
    Parse incoming SMS for command pattern.
    
    Examples:
        "HELP ABC123" → ("HELP", "ABC123")
        "help abc123" → ("HELP", "ABC123")
        "random text" → (None, None)
    """
    text = text.strip().upper()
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
    """
    # Mock response
    return ["+254727552624", "+254707455425"]

async def send_sms_reply(phone_number: str, message: str):
    """
    Send a direct SMS reply to a specific phone number.
    """
    url = "https://api.africastalking.com/version1/messaging"
    headers = {
        "apiKey": AFRICA_TALKING_API_KEY,
        "Accept": "application/json",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    data = {
        "username": AFRICA_TALKING_USERNAME,
        "to": phone_number,
        "message": message,
        "from": AFRICA_TALKING_SENDER_ID,
        "enqueue": 1
    }
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, data=data, headers=headers, timeout=10)
            return resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {"status": resp.status_code}
    except Exception as e:
        logging.error(f"Failed to send SMS reply to {phone_number}: {e}")
        return {"status": "error", "error": str(e)}

async def send_sos_blast(contacts: List[str], rider_code: str, passenger_phone: str, location: str):
    """
    Send an SOS SMS blast to emergency contacts using Africa's Talking Send SMS API.
    """
    url = "https://api.africastalking.com/version1/messaging"
    headers = {
        "apiKey": AFRICA_TALKING_API_KEY,
        "Accept": "application/json",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    to_str = ",".join(contacts)
    message = f"EMERGENCY: Rider {passenger_phone} on trip {rider_code} needs help! Last location: {location}"
    data = {
        "username": AFRICA_TALKING_USERNAME,
        "to": to_str,
        "message": message,
        "from": AFRICA_TALKING_SENDER_ID,
        "bulkSMSMode": 1,
        "enqueue": 1
    }
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, data=data, headers=headers, timeout=10)
            resp_data = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {}
            
            errors = []
            recipients = resp_data.get("SMSMessageData", {}).get("Recipients", [])
            for r in recipients:
                code = r.get("statusCode")
                if code in (402, 403, 405, 500):
                    errors.append({"number": r.get("number"), "statusCode": code, "status": r.get("status")})
            
            return {
                "status": "success" if not errors else "partial_error",
                "api_status_code": resp.status_code,
                "message": resp_data.get("SMSMessageData", {}).get("Message"),
                "recipients": recipients,
                "errors": errors
            }
    except Exception as e:
        return {"status": "error", "error": str(e)}

@router.post("/sms/incoming")
async def incoming_sms_notification(
    date: str = Form(...),
    from_: str = Form(..., alias="from"),
    id: str = Form(...),
    linkId: str = Form(None),
    text: str = Form(...),
    to: str = Form(...),
    cost: str = Form(None),
    networkCode: str = Form(None)
):
    """
    Handle incoming SMS notifications from Africa's Talking.
    This endpoint receives POST requests with form-urlencoded fields.
    Always return HTTP 200 to acknowledge receipt.
    """
    # Log the incoming SMS
    logging.info(f"Incoming SMS: from={from_} to={to} text={text} date={date} id={id} networkCode={networkCode} cost={cost}")
    # Here you can add your business logic (e.g., trigger SOS, auto-reply, etc.)
    # For demo, just acknowledge
    return JSONResponse({"status": "received"})

@router.post("/sms/dlr")
async def delivery_report_notification(
    id: str = Form(...),
    status: str = Form(...),
    phoneNumber: str = Form(...),
    networkCode: str = Form(...),
    failureReason: str = Form(None),
    retryCount: int = Form(None)
):
    """
    Handle delivery report notifications from Africa's Talking.
    Always return HTTP 200 to acknowledge receipt.
    """
    logging.info(f"DLR: id={id} status={status} phoneNumber={phoneNumber} networkCode={networkCode} failureReason={failureReason} retryCount={retryCount}")
    return JSONResponse({"status": "received"})

@router.post("/sms/optout")
async def bulk_sms_optout_notification(
    senderId: str = Form(...),
    phoneNumber: str = Form(...)
):
    """
    Handle bulk SMS opt-out notifications from Africa's Talking.
    Always return HTTP 200 to acknowledge receipt.
    """
    logging.info(f"Opt-out: senderId={senderId} phoneNumber={phoneNumber}")
    return JSONResponse({"status": "received"})

@router.post("/sms/subscription")
async def subscription_notification(
    phoneNumber: str = Form(...),
    shortCode: str = Form(...),
    keyword: str = Form(...),
    updateType: str = Form(...)
):
    """
    Handle subscription notifications from Africa's Talking.
    Always return HTTP 200 to acknowledge receipt.
    """
    logging.info(f"Subscription: phoneNumber={phoneNumber} shortCode={shortCode} keyword={keyword} updateType={updateType}")
    return JSONResponse({"status": "received"})

