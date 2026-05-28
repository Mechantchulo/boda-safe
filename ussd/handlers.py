
# USSD state machine for BodaSafe
from fastapi import Form
from fastapi.responses import PlainTextResponse

def ussd_logic(text: str, phone_number: str):
    parts = text.split("*") if text else []

    if text == "":
        return "CON Welcome to BodaSafe\n1. Register as Rider\n2. Start Trip"

    elif parts[0] == "1":
        if len(parts) == 1:
            return "CON Enter your National ID:"
        else:
            import random
            national_id = parts[1]
            rider_code = str(random.randint(1000, 9999))
            # TODO: Save rider registration to DB using phone_number, national_id, and rider_code
            # e.g., create_rider(phone_number, national_id, rider_code)
            return f"END Registered! Your rider code is: {rider_code}"

    elif parts[0] == "2":
        if len(parts) == 1:
            return "CON Enter rider code:"
        else:
            import random
            rider_code = parts[1]
            sos_code = str(random.randint(1000, 9999))
            # TODO: Start trip in DB using phone_number, rider_code, and sos_code
            # TODO: Send SOS SMS to contacts
            return f"END Trip started. Your SOS code: {sos_code}"

    else:
        return "END Invalid choice"


async def handle_ussd(
    sessionId: str = Form(...),
    phoneNumber: str = Form(...),
    text: str = Form(""),
    serviceCode: str = Form(...)
):
    response = ussd_logic(text, phoneNumber)
    return PlainTextResponse(response, media_type="text/plain")
