import os
import logging

from strands import Agent, tool
from strands.models.bedrock import BedrockModel
from strands_tools import retrieve, current_time

from lab3_restaurant_assistant.tools.get_booking_details import get_booking_details
from lab3_restaurant_assistant.tools.create_booking import create_booking
from lab3_restaurant_assistant.tools.delete_booking import delete_booking


# -----------------------------
# Config (NO SSM)
# -----------------------------
AWS_REGION = os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "us-west-2"))
TABLE_NAME = os.getenv("RESTAURANT_TABLE_NAME", "restaurant-assistant-bookings")
KB_ID = os.getenv("RESTAURANT_KB_ID", "R0X49YS7LT")

# Make tools pick these up (they read env vars)
os.environ["AWS_REGION"] = AWS_REGION
os.environ["RESTAURANT_TABLE_NAME"] = TABLE_NAME
os.environ["RESTAURANT_KB_ID"] = KB_ID


# -----------------------------
# Logging (workshop-friendly)
# -----------------------------
logging.getLogger("strands").setLevel(logging.INFO)
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler()],
)


# -----------------------------
# Bedrock model (non-streaming to avoid IAM stream perms)
# -----------------------------
model = BedrockModel(
    model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    region_name=AWS_REGION,
    streaming=False,
    temperature=0.2,
    additional_request_fields={"thinking": {"type": "disabled"}},
)

system_prompt = f"""
You are a restaurant booking assistant.

Capabilities:
- Suggest restaurants using a Bedrock Knowledge Base (KB_ID={KB_ID})
- Create, retrieve, and delete bookings stored in DynamoDB (TABLE={TABLE_NAME})

Behavior rules:
1) Knowledge Base usage:
   - Attempt KB retrieval at most ONCE per user request.
   - If retrieval fails or returns no results, say:
     "I couldn’t access the restaurant knowledge base right now."
   - Then offer either:
     a) booking at a specific restaurant, OR
     b) 2–3 popular areas or cuisines.
   - Do NOT retry, do NOT repeat the same message again.

2) Booking rules:
   - Only create, retrieve, or delete bookings when the user intent is explicit.
   - Always require: restaurant_name, date (YYYY-MM-DD), time (HH:MM, 24h), guest_name, num_guests.
   - Reject relative dates like today/tomorrow.

3) Response style:
   - Be concise.
   - No repeated paragraphs.
   - No excessive apologies.
   - Stay within restaurant booking scope only.

4) After successful booking:
   - Confirm once.
   - Provide booking_id.
   - Ask if further help is needed.
""".strip()


# -----------------------------
# Tools
# -----------------------------
@tool
def kb_retrieve(query: str) -> str:
    """Retrieve grounded info from the restaurant knowledge base."""
    try:
        # NOTE: strands_tools.retrieve commonly expects `region`, not `region_name`
        return retrieve(query=query, knowledge_base_id=KB_ID, region=AWS_REGION)
    except Exception as e:
        # Make the failure visible so you can debug permissions vs params
        return f"KB retrieve failed: {type(e).__name__}: {e}"


agent = Agent(
    model=model,
    system_prompt=system_prompt,
    tools=[kb_retrieve, current_time, get_booking_details, create_booking, delete_booking],
)


def _render_response(result) -> str:
    """Best-effort: show actual assistant message if available."""
    if hasattr(result, "message"):
        return str(result.message)
    return str(result)


if __name__ == "__main__":
    print("Using region:", AWS_REGION)
    print("Using DynamoDB table:", TABLE_NAME)
    print("Using Knowledge Base ID:", KB_ID)
    print("\n(Type 'bye' or 'quit' to exit)\n")

    while True:
        user_input = input("You> ").strip()

        if user_input.lower() in {"bye", "quit", "exit"}:
            print("Agent> Goodbye! 👋")
            break

        if not user_input:
            continue

        result = agent(user_input)
        print("\nAgent>", _render_response(result))

        try:
            print("\n[metrics]", result.metrics)
        except Exception:
            pass
