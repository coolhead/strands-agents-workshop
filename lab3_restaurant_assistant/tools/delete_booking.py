import os
import boto3
from strands import tool

AWS_REGION = os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "us-west-2"))
TABLE_NAME = os.getenv("RESTAURANT_TABLE_NAME", "restaurant-assistant-bookings")

dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
table = dynamodb.Table(TABLE_NAME)

@tool
def delete_booking(booking_id: str, restaurant_name: str) -> str:
    """Delete an existing booking_id at restaurant_name."""
    try:
        resp = table.delete_item(
            Key={"booking_id": booking_id, "restaurant_name": restaurant_name}
        )
        code = resp.get("ResponseMetadata", {}).get("HTTPStatusCode")
        if code == 200:
            return f"Booking deleted ✅ id={booking_id} restaurant={restaurant_name}"
        return f"Delete booking returned HTTP {code} (unexpected)."
    except Exception as e:
        return f"Delete booking failed: {type(e).__name__}: {e}"
