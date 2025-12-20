# Strands Agents – Workshop Exercises (AI for Bharat)

This repository contains hands-on experiments and fixes implemented while completing the AI for Bharat Strands Agents workshop using Kiro-assisted development.

## Lab 1 – First Agent & Bedrock IAM Issue

**Problem**
Initial Strands agent execution failed due to AWS Bedrock streaming permissions (`InvokeModelWithResponseStream`) not being allowed for the workshop IAM role.

**Root Cause**
Strands Agents default to streaming execution paths, which are restricted in the Workshop Studio AWS role.

**Resolution (Kiro-assisted)**
- Identified streaming vs non-streaming execution behavior in Strands
- Switched to explicit non-streaming `BedrockModel(streaming=False)`
- Verified successful agent execution with workshop-approved Bedrock model

**Outcome**
First Strands agent executed successfully in the constrained workshop environment.

**Note:** Alternative suggestions (switching providers or modifying IAM) were intentionally avoided to stay within workshop constraints.

## How Kiro Helped

Kiro was used as a debugging and reasoning assistant to:
- Analyze AWS Bedrock permission errors
- Identify streaming vs non-streaming execution paths in Strands Agents
- Adapt agent configuration to work within workshop IAM constraints

This enabled faster issue resolution without modifying restricted AWS resources.
Detailed Kiro interaction summaries are documented in `.kiro/interaction-log.md`.


## Known Constraints

- Workshop IAM roles may restrict Bedrock **streaming APIs** (e.g., `InvokeModelWithResponseStream`)
- Model access is limited to workshop-enabled inference profiles / regions
- All solutions avoid modifying IAM policies (workshop-safe)

## Scope

This repository focuses on completing the core Lab 1 objectives:
- Successful Strands agent execution
- Bedrock non-streaming workaround
- Tool usage demonstration (calculator + custom tool)

The implementation is intentionally minimal and aligned with workshop constraints,
without modifying IAM policies or switching model providers.


### Evidence

![Lab 1 – Simple Strands Agent Execution](docs/lab1_simple_agent_joke.png)

## Lab 2 – Ollama Model Provider (Local)

This lab demonstrates switching from Amazon Bedrock to a local Ollama-backed model
without changing agent logic.

- Ollama server runs locally (`ollama serve`)
- Model pulled locally (`llama3.1`)
- Agent configured using `OllamaModel`
- No AWS credentials or IAM permissions required

This highlights Strands Agents’ clean model provider abstraction.

### Evidence

![Lab 2 – Tools Agent Invocation](docs/lab2_tools_agent.png)


## Lab 3 – Restaurant Assistant (Tools + AWS Integration)

This lab implements a simple “restaurant assistant” agent using Strands tools and AWS resources.

### What it covers
- A Strands Agent that calls tool functions for booking-related actions
- Tool organization under `lab3_restaurant_assistant/tools/`
- AWS integration patterns used in the workshop (boto3 usage and environment-driven configuration)

### Folder
- `lab3_restaurant_assistant/` – Agent + tools for booking workflows


### Evidence

![Lab 3 – Restaurant Assistant Agent](docs/lab3_restaurant_assistant_agent.png)


## Lab 4 – MCP Tools (AWS Docs MCP + CDK MCP via stdio)

This lab demonstrates extending Strands Agents using **Model Context Protocol (MCP)** servers over **stdio**.

### What it covers
- Connecting to MCP servers via `stdio_client(...)`
- AWS Documentation MCP server:
  - `search_documentation`
  - `read_documentation`
  - `recommend`
- CDK MCP server:
  - `CDKGeneralGuidance` and other CDK helper tools
- Producing tool-traceable output (shows which tools were called and when)

### Key constraints handled
- Workshop IAM roles may not allow **Bedrock streaming** (`InvokeModelWithResponseStream`)
- Some Strands defaults use streaming unless explicitly disabled

### Files
- `lab4_mcp_stdio_agent.py` – MCP-enabled agent example

### Evidence

![Lab 4 – MCP stdio Agent Execution](docs/lab4_mcp_stdio_agent.png)

## Lab 5 – Advanced Processing of Agent Responses (Streaming + Callback Handlers)

This lab demonstrates how to intercept and process agent events during execution using two approaches.

### What it covers
- **FastAPI streaming endpoint** using `agent.stream_async(...)`
- **Callback handler** to intercept:
  - model output (`data`)
  - tool usage (`current_tool_use`)

### Key constraint handled
- Workshop IAM role may restrict Bedrock streaming APIs (`InvokeModelWithResponseStream`),
  so demos can be configured using non-streaming Bedrock model settings when needed.

### Files
- `lab5_fastapi_stream.py` – FastAPI endpoint that streams agent output to clients
- `lab5_callback_handler.py` – Callback handler example that highlights tool usage and model output

### Evidence

![Lab 5 – Streaming Agent with Callbacks](docs/lab5_fastapi_callback_handler_agent.png)


## Lab 6 – Guardrails (Safety Enforcement)

This lab demonstrates enforcing safety and policy constraints using Amazon Bedrock Guardrails.

### What it covers
- Attaching a Bedrock Guardrail to a Strands Agent
- Blocking restricted financial advice (fiduciary guidance)
- Explicit `guardrail_intervened` stop reason returned by the model

### Evidence

![Lab 6 – Guardrail Intervention](docs/lab6_guardrails_intervened.png)
