import os
import logging

import boto3
from strands import Agent
from strands.models.bedrock import BedrockModel
from strands_tools import retrieve, current_time

from lab3_restaurant_assistant.tools.get_booking_details import get_booking_details
from lab3_restaurant_assistant.tools.create_booking import create_booking
from lab3_restaurant_assistant.tools.delete_booking import delete_booking


# -----------------------------
# Config
# -----------------------------
KB_NAME = "restaurant-assistant"
AWS_REGION = os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "us-west-2"))

# IAM in Workshop Studio blocks ssm:GetParameter for your role.
# So we use env vars first, then safe fallbacks from what you already listed.
TABLE_NAME = os.getenv("RESTAURANT_TABLE_NAME", "restaurant-assistant-bookings")
KB_ID = os.getenv("RESTAURANT_KB_ID", "R0X49YS7LT")


# -----------------------------
# Logging (workshop-friendly)
# -----------------------------
logging.getLogger("strands").setLevel(logging.INFO)
logging.basicConfig(
    format="%(levelname)s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler()],
)


# -----------------------------
# AWS clients (DDB via explicit table name)
# -----------------------------
dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
table = dynamodb.Table(TABLE_NAME)

# If your tool modules expect globals, pass them in via env vars too
# (so tools can read them without SSM)
os.environ["RESTAURANT_TABLE_NAME"] = TABLE_NAME
os.environ["RESTAURANT_KB_ID"] = KB_ID
os.environ["AWS_REGION"] = AWS_REGION


# -----------------------------
# Bedrock model (non-streaming to avoid workshop IAM issues)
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

You can:
- suggest places to eat using a Bedrock Knowledge Base (KB_ID={KB_ID})
- create, look up, and delete bookings stored in DynamoDB (TABLE={TABLE_NAME})

Rules:
- Always confirm restaurant name, date (YYYY-MM-DD), time (HH:MM), guest name, and num_guests before creating a booking.
- If the user uses relative dates like "today/tomorrow", ask for an absolute YYYY-MM-DD date.
- Keep responses concise.
""".strip()


# -----------------------------
# Tools
# -----------------------------
# IMPORTANT:
# - retrieve tool needs knowledge_base_id and region in call-time args.
# - We’ll wrap it with a tiny adapter tool so the agent can call it without guessing.
from strands import tool

@tool
def kb_retrieve(query: str) -> str:
    """Retrieve grounded info from the restaurant knowledge base."""
    # strands_tools.retrieve expects kwargs like knowledge_base_id, region, query
    return retrieve(query=query, knowledge_base_id=KB_ID, region_name=AWS_REGION)

agent = Agent(
    model=model,
    system_prompt=system_prompt,
    tools=[kb_retrieve, current_time, get_booking_details, create_booking, delete_booking],
)

if __name__ == "__main__":
    print("Using region:", AWS_REGION)
    print("Using DynamoDB table:", TABLE_NAME)
    print("Using Knowledge Base ID:", KB_ID)

    # Sample prompt from the lab
    result = agent("Hi, where can I eat in San Francisco?")
    print(result)

    # Optional: print metrics
    try:
        print("Metrics:", result.metrics)
    except Exception:
        pass
