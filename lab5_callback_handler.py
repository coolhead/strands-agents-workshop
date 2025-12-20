from __future__ import annotations

from strands import Agent, tool
from strands.models.bedrock import BedrockModel

AWS_REGION = "us-west-2"


@tool
def calculator(expression: str) -> str:
    """Simple calculator tool. Example input: '42+7'."""
    try:
        # safe-ish for workshop; keep it minimal
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except Exception as e:
        return f"Error evaluating expression: {e}"


def custom_callback_handler(**kwargs):
    # Model streaming tokens / partial output
    if "data" in kwargs and kwargs["data"]:
        print(kwargs["data"], end="", flush=True)

    # Tool usage
    if "current_tool_use" in kwargs and kwargs["current_tool_use"].get("name"):
        print(f"\n\nUSING TOOL: {kwargs['current_tool_use']['name']}\n", flush=True)


def main():
    # IMPORTANT: streaming=False to avoid InvokeModelWithResponseStream permissions
    model = BedrockModel(
        model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
        region_name=AWS_REGION,
        streaming=False,
        temperature=0.2,
        additional_request_fields={"thinking": {"type": "disabled"}},
    )

    agent = Agent(
        model=model,
        tools=[calculator],
        callback_handler=custom_callback_handler,
        system_prompt=(
            "You may use the calculator tool for arithmetic. "
            "Be concise."
        ),
    )

    print("\n--- Agent run ---\n")
    agent("Calculate 42+7 and tell me the capital of France.")


if __name__ == "__main__":
    main()
