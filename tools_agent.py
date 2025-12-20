# tools_agent.py
import os
import logging
import warnings

# Optional: silence a known warning some environments show
warnings.filterwarnings(action="ignore", message=r"datetime\.datetime\.utcnow")

# Force non-streaming globally (extra safety)
os.environ["STRANDS_STREAMING"] = "false"

from strands import Agent, tool
from strands_tools import calculator
from strands.models.bedrock import BedrockModel

# --- Logging (optional) ---
logging.getLogger("strands").setLevel(logging.INFO)
logging.basicConfig(
    format="%(levelname)s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler()],
)

# --- Bedrock model (non-streaming) ---
bedrock_model = BedrockModel(
    model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    region_name="us-west-2",
    streaming=False,     # key line
    temperature=0.2,
)

# --- Custom tool ---
@tool
def weather(city: str = "Hyderabad") -> str:
    """Return a dummy weather report for a city (workshop example)."""
    return f"{city}: sunny (dummy tool)"

# --- Agent ---
agent = Agent(
    model=bedrock_model,
    tools=[calculator, weather],
    system_prompt=(
        "You are a helpful assistant. "
        "Use tools when needed. "
        "Do NOT narrate steps or tool usage. "
        "Return only the final answer."
    ),
)

def extract_final_text(resp) -> str:
    """
    Strands response objects can render with duplicated text when printed directly.
    This extracts only text blocks from resp.content when available.
    Falls back to str(resp).
    """
    # If it's already a plain string
    if isinstance(resp, str):
        return resp.strip()

    # If it has 'content' blocks
    content = getattr(resp, "content", None)
    if content:
        parts = []
        for block in content:
            # block may be object with .text
            if hasattr(block, "text") and block.text:
                parts.append(block.text)
            # or dict with "text"
            elif isinstance(block, dict) and block.get("text"):
                parts.append(block["text"])
        if parts:
            return "\n".join(parts).strip()

    # Last resort
    return str(resp).strip()

if __name__ == "__main__":
    # 1) Normal tool-using conversation (clean final output)
    resp = agent("What is the weather today in Hyderabad? Also compute d^2/dx^2 sin(x).")
    print(extract_final_text(resp))

    # 2) Direct tool invocation demo (prints tool result only)
    direct = agent.tool.calculator(expression="sin(x)", mode="derive", wrt="x", order=2)
    # direct is usually a dict like {"status": "...", "content": [{"text":"..."}], ...}
    direct_content = direct.get("content", direct)
    print("\nDirect tool call (calculator) =>", direct_content)
