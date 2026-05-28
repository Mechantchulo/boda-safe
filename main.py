from fastapi import FastAPI, Form, Request, Response, status
from fastapi.responses import PlainTextResponse
import os
from dotenv import load_dotenv
from ussd.handlers import handle_ussd
from sms.handlers import parse_sms_text, get_emergency_contacts, send_sos_blast, send_sms_reply
import africastalking
import asyncio
import logging

load_dotenv()

# --- Africa's Talking SDK initialization (ONCE at startup) ---
AT_USERNAME = os.getenv("AFRICA_TALKING_USERNAME")
AT_API_KEY = os.getenv("AFRICA_TALKING_API_KEY")
AT_SENDER_ID = os.getenv("AFRICA_TALKING_SENDER_ID", "BodaSafe")
africastalking.initialize(AT_USERNAME, AT_API_KEY)
def get_sms_service():
    return africastalking.SMS

app = FastAPI(title="BodaSafe")

@app.get("/health")
async def health():
    """Basic health check."""
    return {"status": "ok"}

@app.post("/ussd", response_class=PlainTextResponse)
async def ussd_webhook(
    sessionId: str = Form(...),
    phoneNumber: str = Form(...),
    text: str = Form(""),
    serviceCode: str = Form(...)
):
    """
    Webhook endpoint for Africa's Talking USSD.
    Receives POST with form data, returns text/plain.
    """
    response = await handle_ussd(sessionId, phoneNumber, text, serviceCode)
    return response

@app.post("/sms", response_class=PlainTextResponse)
async def sms_webhook(
    from_: str = Form(..., alias="from"),
    to: str = Form(...),
    text: str = Form(...),
    date: str = Form(...),
    id: str = Form(...)
):
    """
    Webhook endpoint for Africa's Talking inbound SMS notifications.
    Reads data sent from the form fields of the POST request.
    Always return HTTP 200 immediately to confirm receipt.
    """
    command, ride_code = parse_sms_text(text)
    
    if command == "HELP":
        emergency_contacts = await get_emergency_contacts(ride_code)
        
        # In a real app, query location from trips table
        location = "Unknown"
        
        result = await send_sos_blast(
            contacts=emergency_contacts,
            rider_code=ride_code,
            passenger_phone=from_,
            location=location
        )
        logging.info(f"SOS Blast result: {result}")
        
        # Send confirmation back to the sender
        await send_sms_reply(
            phone_number=from_,
            message=f"BodaSafe Alert: We have received your distress signal for trip {ride_code} and notified your emergency contacts."
        )
    else:
        # Invalid format reply
        await send_sms_reply(
            phone_number=from_,
            message="BodaSafe: Invalid format. Please send HELP followed by your ride code. Example: HELP 1234"
        )
        
    return "OK"

@app.post("/sms/incoming", response_class=PlainTextResponse)
async def sms_incoming_callback(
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
    Africa's Talking Incoming SMS callback endpoint.
    Set this as your incoming messages callback URL in the dashboard:
    https://2d3f-41-139-168-163.ngrok-free.app/sms/incoming
    """
    logging.info(f"Incoming SMS: from={from_} to={to} text={text} date={date} id={id} networkCode={networkCode} cost={cost}")
    return {"status": "received"}

# ---
# Why wrap SDK in asyncio.to_thread()? The africastalking SDK is synchronous (blocking),
# so running it in a thread prevents blocking the FastAPI event loop and keeps the app responsive.
#
# Why always return 200? Africa's Talking expects HTTP 200 to confirm receipt. If you return 500,
# AT will retry the webhook, causing duplicate SOS alerts. Always return 200, even on errors.
#
# To switch from sandbox to live: change AT_USERNAME and AT_API_KEY in your environment variables.
#
# pip install africastalking
#
# To test:
# 1. Run: uvicorn main:app --reload
# 2. Run: ngrok http 8000
# 3. Set your AT webhook to https://<ngrok-id>.ngrok.io/sms
# 4. Use the AT simulator to send "HELP 9271" to your shortcode
# 5. Check logs for: AT SDK response: ...

# Why must Content-Type be application/x-www-form-urlencoded?
# - Africa's Talking Send SMS API expects form data, not JSON. Sending JSON will result in 415 Unsupported Media Type errors.
# - The 'to' field must be a comma-separated string, not a list/array.
# - Always set Accept: application/json to get structured responses.

# Why always return HTTP 200?
# - Africa's Talking expects 200 OK to confirm receipt, regardless of processing success.
# - This prevents repeated delivery attempts and ensures a smooth user experience for the sender.
# - Any errors (invalid code, no contacts, SMS API issues) should be logged internally, not surfaced to the sender.

# 3 most common mistakes integrating Africa's Talking Send SMS API:
# 1. Sending JSON instead of form-urlencoded data (causes 415 errors).
# 2. Passing a list/array to 'to' instead of a comma-separated string.
# 3. Not handling per-recipient status codes (e.g., 402 InvalidSenderId, 403 InvalidPhoneNumber, 405 InsufficientBalance, 500 InternalServerError) — always check Recipients[].

# Why always return HTTP 200?
# - Africa's Talking expects 200 OK to confirm receipt, regardless of processing success.
# - This prevents repeated delivery attempts and ensures a smooth user experience for the sender.
# - Any errors (invalid code, no contacts, SMS API issues) should be logged internally, not surfaced to the sender.

# 3 most common mistakes integrating Africa's Talking Bulk SMS API:
# 1. Not setting 'enqueue=1' (causes blocking and slow responses; always use async delivery for bulk/SOS).
# 2. Forgetting required headers (apiKey, Content-Type, Accept) — missing these leads to 401/415 errors.
# 3. Not handling per-recipient status codes (e.g., 402 InvalidSenderId, 405 InsufficientBalance, 500 InternalServerError) — always check Recipients[].

