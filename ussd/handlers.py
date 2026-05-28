from fastapi import Form
from db.connection import get_db_connection, return_db_connection

def parse_menu_state(text: str):
    """
    Parse the text field to understand user's current state.
    
    Examples:
        "" → first_menu
        "1" → registering
        "1*254700" → registering with phone number
        "2" → start_trip
        "3" → sos_alert
    """
    if not text:
        return "first_menu", []
    
    parts = text.split("*")
    state = parts[0]  # first digit is the menu choice
    args = parts[1:]  # remaining parts are data
    
    return state, args


def first_menu():
    """Welcome menu - user's first interaction."""
    menu = (
        "Welcome to BodaSafe\n"
        "1. Register\n"
        "2. Start Trip\n"
        "3. Emergency SOS"
    )
    return f"CON {menu}"


def register_menu(phone_number: str, args: list):
    """Handle registration flow."""
    
    # State 1: Ask for name
    if len(args) == 0:
        return f"CON Enter your name:"
    
    # State 1*name: Confirm registration
    name = args[0]
    rider_name_display = name.replace("+", " ").strip()
    
    menu = (
        f"Please confirm:\n"
        f"Name: {rider_name_display}\n"
        f"Phone: {phone_number}\n"
        f"1. Confirm\n"
        f"2. Cancel"
    )
    return f"CON {menu}"


def start_trip_menu(phone_number: str, args: list):
    """Handle start trip flow."""
    
    # State 2: Ask for destination
    if len(args) == 0:
        return f"CON Enter destination:"
    
    # State 2*destination: Confirm trip
    destination = args[0]
    
    menu = (
        f"Trip details:\n"
        f"Destination: {destination}\n"
        f"1. Start Trip\n"
        f"2. Cancel"
    )
    return f"CON {menu}"


def sos_menu():
    """Handle SOS alert."""
    menu = "SOS Alert sent. Help is on the way. Stay safe!"
    return f"END {menu}"


async def handle_ussd(
    sessionId: str = Form(...),
    phoneNumber: str = Form(...),
    text: str = Form(""),
    serviceCode: str = Form(...)
):
    """
    Main USSD webhook handler.
    Receives POST from Africa's Talking with form data.
    """
    
    state, args = parse_menu_state(text)
    
    # Route to correct handler
    if state == "first_menu" or text == "":
        response = first_menu()
    elif state == "1":
        response = register_menu(phoneNumber, args)
    elif state == "2":
        response = start_trip_menu(phoneNumber, args)
    elif state == "3":
        response = sos_menu()
    else:
        response = f"END Invalid menu. Please try again."
    
    return response
