# Kiro Interaction Log

## Session 1 – Bedrock Streaming Failure

**Prompt to Kiro**
Strands agent fails with AccessDeniedException for InvokeModelWithResponseStream when running a simple agent using AWS Bedrock. Workshop IAM roles cannot be modified. How can I resolve this while staying within workshop constraints?

**Kiro Guidance**
- Identified Bedrock streaming permission as the root cause
- Suggested alternative providers (OpenAI, Ollama)
- Suggested adding IAM permissions for streaming

**Decision Taken**
- Rejected provider switching and IAM modification to stay aligned with workshop rules
- Implemented non-streaming BedrockModel configuration instead

**Outcome**
Agent executed successfully using Bedrock without streaming.
