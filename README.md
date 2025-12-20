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

- Workshop AWS roles do not allow Bedrock streaming APIs
- Model selection is limited to workshop-enabled inference profiles
- All solutions are implemented without changing IAM policies

## Scope

This repository focuses on completing the core Lab 1 objectives:
- Successful Strands agent execution
- Bedrock non-streaming workaround
- Tool usage demonstration (calculator + custom tool)

The implementation is intentionally minimal and aligned with workshop constraints,
without modifying IAM policies or switching model providers.

## Lab 2 – Ollama Model Provider (Local)

This lab demonstrates switching from Amazon Bedrock to a local Ollama-backed model
without changing agent logic.

- Ollama server runs locally (`ollama serve`)
- Model pulled locally (`llama3.1`)
- Agent configured using `OllamaModel`
- No AWS credentials or IAM permissions required

This highlights Strands Agents’ clean model provider abstraction.
