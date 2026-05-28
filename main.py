from fastapi import FastAPI, Form
from fastapi.responses import PlainTextResponse
import os
from dotenv import load_dotenv
from ussd.handlers import handle_ussd
from sms.handlers import handle_sms

load_dotenv()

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

@app.post("/sms")
async def sms_webhook(
    from_: str = Form(...),
    text: str = Form(...),
    date: str = Form(None),
    id: str = Form(None)
):
    """
    Webhook endpoint for Africa's Talking inbound SMS.
    Receives POST with form data, returns JSON acknowledgment.
    """
    response = await handle_sms(from_, text, date, id)
    return response

# TODO: Add database persistence for registrations and trips

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
