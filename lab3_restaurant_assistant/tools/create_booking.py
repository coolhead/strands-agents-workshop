import os
import uuid
import re
import boto3
from strands import tool

AWS_REGION = os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "us-west-2"))
TABLE_NAME = os.getenv("RESTAURANT_TABLE_NAME", "restaurant-assistant-bookings")

dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
table = dynamodb.Table(TABLE_NAME)

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TIME_RE = re.compile(r"^\d{2}:\d{2}$")

@tool
def create_booking(date: str, hour: str, restaurant_name: str, guest_name: str, num_guests: int) -> str:
    """
    Create a new booking at restaurant_name.

    Rules:
    - date must be YYYY-MM-DD (no today/tomorrow)
    - hour must be HH:MM 24h
    """
    if not DATE_RE.match(date):
        return "Please provide date in YYYY-MM-DD (no relative dates like today/tomorrow)."
    if not TIME_RE.match(hour):
        return "Please provide time in HH:MM (24-hour format)."
    if num_guests <= 0:
        return "num_guests must be a positive integer."

    booking_id = str(uuid.uuid4())[:8]
    try:
        table.put_item(
            Item={
                "booking_id": booking_id,
                "restaurant_name": restaurant_name,
                "date": date,
                "name": guest_name,
                "hour": hour,
                "num_guests": int(num_guests),
            }
        )
        return f"Reservation created ✅ Booking id: {booking_id}"
    except Exception as e:
        return f"Create booking failed: {type(e).__name__}: {e}"
