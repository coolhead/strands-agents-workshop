import warnings
warnings.filterwarnings(action="ignore", message=r"datetime.datetime.utcnow")

from strands import Agent
from strands.models.bedrock import BedrockModel

# Force NON-streaming Bedrock calls (uses Converse, not ConverseStream)
model = BedrockModel(
    model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    streaming=False,
    region_name="us-west-2",
)

agent = Agent(
    model=model,
    system_prompt="You are a helpful assistant that provides concise responses."
)

print(agent("Hello! Tell me a joke."))
