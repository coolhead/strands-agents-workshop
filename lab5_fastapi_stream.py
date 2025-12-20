from __future__ import annotations

import asyncio
from typing import AsyncGenerator

from fastapi import FastAPI
from pydantic import BaseModel
from starlette.responses import StreamingResponse

from strands import Agent, tool
from strands.models.bedrock import BedrockModel

AWS_REGION = "us-west-2"

# IMPORTANT: use NON-streaming Bedrock to avoid ConverseStream / InvokeModelWithResponseStream permissions
MODEL_ID = "us.anthropic.claude-3-7-sonnet-20250219-v1:0"


@tool
def calculator(expression: str) -> str:
    """Evaluate a simple arithmetic expression."""
    try:
        # NOTE: workshop demo only; don't use eval() in real prod.
        return str(eval(expression, {"__builtins__": {}}, {}))
    except Exception as e:
        return f"Error evaluating expression: {e}"


@tool
def weather_forecast(city: str, days: int = 3) -> str:
    """Return a stub weather forecast."""
    return f"Weather forecast for {city} for the next {days} days..."


def build_agent() -> Agent:
    model = BedrockModel(
        model_id=MODEL_ID,
        region_name=AWS_REGION,
        streaming=False,  # ✅ critical
        temperature=0.2,
        additional_request_fields={"thinking": {"type": "disabled"}},
    )

    return Agent(
        model=model,
        tools=[calculator, weather_forecast],
        callback_handler=None,
        system_prompt=(
            "You are a helpful assistant.\n"
            "If you need arithmetic, call calculator.\n"
            "If you need weather, call weather_forecast.\n"
            "Answer concisely.\n"
        ),
    )


app = FastAPI()


class PromptRequest(BaseModel):
    prompt: str


@app.get("/")
def root():
    return {"status": "ok", "hint": "POST /stream with JSON {'prompt': '...'}"}


@app.post("/stream")
async def stream_response(request: PromptRequest):
    agent = build_agent()

    async def generate():
        try:
            async for event in agent.stream_async(request.prompt):
                chunk = event.get("data")
                if chunk:
                    yield chunk
            yield "\n"
        except Exception as e:
            yield f"\nError: {str(e)}\n"

    return StreamingResponse(generate(), media_type="text/plain")
