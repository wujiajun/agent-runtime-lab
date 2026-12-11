# 0001: Two LLM providers behind one port

- **Status:** Accepted (lesson 0.24, 2026-12-09)

## Context

PLAN.md requires two LLM providers behind an `LLMGateway` port, to prove that
application code does not depend on a vendor SDK. The choice was deferred to
lesson 0.24.

## Decision

- Provider A: Anthropic (Claude), through the official `anthropic` SDK. Used
  from lesson 0.24; adapter in lesson 1.7.
- Provider B: OpenAI, through the official `openai` SDK. Adapter in lesson 1.16.
- Model IDs live in configuration (`ARL_LLM_MODEL`), never in code.
- Models and prices are checked against official pages when an adapter is
  written, never taken from memory.

## Consequences

- The two APIs differ in message shape, tool-call round trip and errors, so
  passing the same tests with both adapters is a real test of the port.
- Two SDKs, two sets of credentials and two price tables to keep current.
- Both SDKs depend on `httpx2`, while the project's own HTTP code uses `httpx`.
