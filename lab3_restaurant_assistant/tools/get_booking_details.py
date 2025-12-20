import os
import boto3
from strands import tool

AWS_REGION = os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "us-west-2"))
TABLE_NAME = os.getenv("RESTAURANT_TABLE_NAME", "restaurant-assistant-bookings")

dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
table = dynamodb.Table(TABLE_NAME)

@tool
def get_booking_details(booking_id: str, restaurant_name: str) -> str:
    """Get booking details for booking_id at restaurant_name."""
    try:
        resp = table.get_item(
            Key={"booking_id": booking_id, "restaurant_name": restaurant_name}
        )
        item = resp.get("Item")
        if not item:
            return f"No booking found for id={booking_id} at restaurant={restaurant_name}."
        return (
            f"Booking found ✅\n"
            f"- booking_id: {item.get('booking_id')}\n"
            f"- restaurant: {item.get('restaurant_name')}\n"
            f"- date: {item.get('date')}\n"
            f"- time: {item.get('hour')}\n"
            f"- name: {item.get('name')}\n"
            f"- guests: {item.get('num_guests')}"
        )
    except Exception as e:
        return f"Get booking failed: {type(e).__name__}: {e}"
