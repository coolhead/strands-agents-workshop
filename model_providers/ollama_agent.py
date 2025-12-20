import os
import logging

# IMPORTANT: disable streaming so you don't get duplicate output
os.environ["STRANDS_STREAMING"] = "false"

from strands import Agent
from strands.models.ollama import OllamaModel

logging.getLogger("strands").setLevel(logging.INFO)
logging.basicConfig(
    format="%(levelname)s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler()],
)

# OllamaModel signature: OllamaModel(host, **model_config)
ollama_model = OllamaModel(
    "http://127.0.0.1:11434",
    model_id="llama3.1:latest",
    temperature=0.3,
)

agent = Agent(
    model=ollama_model,
    system_prompt="You are a concise assistant running locally via Ollama.",
)

resp = agent("In one sentence, what is an AI agent?")
print(str(resp).strip())
