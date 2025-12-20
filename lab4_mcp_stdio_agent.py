# lab4_mcp_stdio_agent.py
from __future__ import annotations

import asyncio
import json
import logging
import re
from dataclasses import dataclass
from typing import Any, Optional

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

from strands import Agent
from strands.models.bedrock import BedrockModel


# -----------------------------
# Config
# -----------------------------
AWS_REGION = "us-west-2"

AWS_DOCS_SERVER = StdioServerParameters(
    command="uvx",
    args=["awslabs.aws-documentation-mcp-server@latest"],
)

CDK_SERVER = StdioServerParameters(
    command="uvx",
    args=["awslabs.cdk-mcp-server@latest"],
)

QUESTION = "I'll answer both of your questions about Amazon Bedrock pricing and CDK best practices."


# -----------------------------
# Clean logs (optional but recommended)
# -----------------------------
logging.getLogger("mcp").setLevel(logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logging.getLogger("asyncio").setLevel(logging.WARNING)


# -----------------------------
# Helpers
# -----------------------------
def as_text(res: Any) -> str:
    """Convert MCP CallToolResult (or similar) to readable text."""
    if res is None:
        return ""
    content = getattr(res, "content", None)
    if content:
        parts = []
        for item in content:
            t = getattr(item, "text", None)
            parts.append(t if t is not None else str(item))
        return "\n".join(parts).strip()
    return str(res).strip()


def extract_first_docs_url(search_text: str) -> Optional[str]:
    """Extract first docs.aws.amazon.com URL from either plaintext or JSON."""
    # plaintext URL
    m = re.search(r"https://docs\.aws\.amazon\.com/[^\s\"']+\.html", search_text)
    if m:
        return m.group(0)

    # JSON search_results
    try:
        data = json.loads(search_text)
        if isinstance(data, dict) and "search_results" in data:
            for r in data["search_results"]:
                url = r.get("url")
                if isinstance(url, str) and url.startswith("https://docs.aws.amazon.com/") and url.endswith(".html"):
                    return url
    except Exception:
        pass

    return None


@dataclass
class ToolCounter:
    start_at: int = 3  # so first tool printed is Tool #4
    n: int = 0

    def __post_init__(self) -> None:
        self.n = self.start_at

    def print_tool(self, tool_name: str) -> None:
        self.n += 1
        print(f"Tool #{self.n}: {tool_name}")


# -----------------------------
# Main
# -----------------------------
async def main() -> None:
    counter = ToolCounter(start_at=3)

    # Non-streaming Bedrock model (avoids bedrock:InvokeModelWithResponseStream permission errors)
    model = BedrockModel(
        model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
        region_name=AWS_REGION,
        streaming=False,
        temperature=0.2,
        additional_request_fields={"thinking": {"type": "disabled"}},
    )

    async with stdio_client(AWS_DOCS_SERVER) as (docs_read, docs_write):
        async with ClientSession(docs_read, docs_write) as docs_session:
            await docs_session.initialize()

            async with stdio_client(CDK_SERVER) as (cdk_read, cdk_write):
                async with ClientSession(cdk_read, cdk_write) as cdk_session:
                    await cdk_session.initialize()

                    # -----------------------------
                    # Expected workshop-style transcript
                    # -----------------------------
                    print(QUESTION)
                    print()

                    # ---- Bedrock pricing ----
                    print("## Amazon Bedrock Pricing\n")
                    print("Let me search for information about Amazon Bedrock pricing:")
                    counter.print_tool("search_documentation")

                    search_res = await docs_session.call_tool(
                        "search_documentation",
                        {"search_phrase": "Amazon Bedrock pricing model", "search_intent": "general", "limit": 5},
                    )
                    search_text = as_text(search_res)

                    url = extract_first_docs_url(search_text) or (
                        "https://docs.aws.amazon.com/bedrock/latest/userguide/bedrock-pricing.html"
                    )

                    print("\nNow let me retrieve the pricing information:")
                    counter.print_tool("read_documentation")

                    read_res = await docs_session.call_tool(
                        "read_documentation",
                        {"url": url, "max_length": 12000, "start_index": 0},
                    )
                    bedrock_doc_md = as_text(read_res)

                    # ---- CDK best practices ----
                    print("\n## CDK Best Practices\n")
                    print("Let's get some general CDK guidance:")
                    counter.print_tool("CDKGeneralGuidance")

                    cdk_res = await cdk_session.call_tool(
                        "CDKGeneralGuidance",
                        {"query": "Key AWS CDK best practices (init, workflow, security, constructs, lambda)"},
                    )
                    cdk_guidance = as_text(cdk_res)

                    print("\nNow I'll provide a concise answer to both your questions:\n")

                    # -----------------------------
                    # Final: Strands Agent WITHOUT MCP tools (prevents deadlocks)
                    # -----------------------------
                    agent = Agent(
                        model=model,
                        system_prompt=(
                            "You are an AWS assistant.\n"
                            "Write the final answer in EXACTLY this structure and tone:\n"
                            "1) A heading '## Amazon Bedrock Pricing Model'\n"
                            "   - A short lead-in sentence: 'Amazon Bedrock uses a pay-as-you-go pricing model based on:'\n"
                            "   - Then a numbered list with three items using bold labels:\n"
                            "       1. **Token-based pricing**: ...\n"
                            "       2. **Model-specific rates**: ...\n"
                            "       3. **Provisioned Throughput option**: ...\n"
                            "   - Then one short paragraph about 'You're only charged...' (no extra fluff).\n"
                            "2) A heading '## CDK Best Practices'\n"
                            "   - A lead-in: 'Key CDK best practices include:'\n"
                            "   - Then a numbered list with 7 items matching:\n"
                            "       - project initialization (cdk init)\n"
                            "       - AWS Solutions Constructs\n"
                            "       - CDK Nag (AwsSolutionsChecks.check(app))\n"
                            "       - workflow bullets (cdk synth, cdk diff)\n"
                            "       - GenAI CDK Constructs\n"
                            "       - Lambda Powertools + layers\n"
                            "       - security first / least privilege\n"
                            "3) End with: 'Would you like more specific details about any particular aspect of these topics?'\n"
                            "Rules:\n"
                            "- Use ONLY the provided excerpts below.\n"
                            "- If exact token rates are missing, do NOT invent them.\n"
                            "- Do NOT include 'Source:' lines.\n"
                        ),
                    )

                    prompt = (
                        "Use the excerpts below to answer.\n\n"
                        f"[Bedrock docs URL]\n{url}\n\n"
                        "[Bedrock documentation excerpt]\n"
                        f"{bedrock_doc_md}\n\n"
                        "[CDK guidance excerpt]\n"
                        f"{cdk_guidance}\n"
                    )

                    resp = agent(prompt)

                    # Print exactly once
                    msg = getattr(resp, "message", None)
                    if isinstance(msg, str) and msg.strip():
                        print(msg.strip())
                    elif isinstance(resp, dict) and "content" in resp and resp["content"]:
                        print(resp["content"][0].get("text", str(resp)).strip())
                    else:
                        print(str(resp).strip())


if __name__ == "__main__":
    asyncio.run(main())
