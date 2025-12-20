import os
import logging

# Optional: load local .env without committing secrets
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

from strands import Agent, tool
from strands.models.litellm import LiteLLMModel
from strands_tools import current_time

logging.getLogger("strands").setLevel(logging.INFO)
logging.basicConfig(
    format="%(levelname)s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler()],
)

# Keys are read from environment variables:
# AZURE_API_KEY, AZURE_API_BASE, AZURE_API_VERSION
openai_model = LiteLLMModel(
    model_id="azure/gpt-4.1-mini",
    params={
        "max_tokens": 512,
        "temperature": 0.3,
        "top_p": 0.9,
        "stream": False,   # keep output clean (no duplicate prints)
    },
)

@tool
def current_weather(city: str) -> str:
    """Get the current weather for a city (dummy implementation)."""
    return f"{city}: Sunny (dummy tool)"

assistant = Agent(
    system_prompt="You answer only time and weather questions. Keep it concise.",
    model=openai_model,
    tools=[current_time, current_weather],
)

print(assistant("What time is it in Seattle and how is the weather?"))
