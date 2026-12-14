# agent-runtime-lab — Learning Plan

> Version v1.3. Status: **approved 2026-12-05**. v1.2 was committed with lesson 0.0a; v1.3 (2026-12-05) folds ASGI/uvicorn, middleware with `contextvars`, and the uvicorn process model into lessons 1.17, 6.1 and 8.8 without adding lessons.
>
> This document defines *what* is learned, *in which order*, and *when it counts as done*. Progress is not tracked here (see §6).

## 1. Destination

**Final product: an after-sales customer-service Agent platform**

- Capabilities:
  - look up orders and shipments;
  - decide return eligibility against the return policy;
  - issue refunds (above a threshold, a human must approve);
  - notify the customer.
- Positioning: it starts as one Agent application and grows into an Agent platform (MCP gateway, multiple agents, observability, deployment).

**Job-search deliverables:**

1. A system that can be demoed live (v9).
2. A 3-minute architecture walkthrough.
3. A "can claim / cannot claim" list for the resume. It contains only what is implemented and tested.
4. Three deep stories that can be told end to end:
   - Side-effect reliability: a timeout is not a failure; idempotency; reconciliation.
   - Recoverable runs: checkpoint, resume, human approval.
   - Evals: protecting Agent behavior with evaluations.

**Direction:** application development → productionization → platform and architecture, in a linear progression. Every stage ends with a complete version you can stop at (v0–v9).

## 2. Constraints and pace

- Time: 1 hour on weekdays, 2 hours per weekend day, about 11 hours a week.
- A lesson takes at most 1 hour and always ends with a commit.
- The plan assumes 7 lessons a week, which leaves room for breaks, review and rework. 170 lessons take about 24 weeks, roughly 6 months.
- Recovering from breaks:
  - Every book page ends with a **recovery point**: where to resume and what to remember.
  - After a break of more than 2 weeks, start with a 15-minute **re-entry**:
    1. Read the last 3 recovery points.
    2. Run the test suite.
    3. Then start the next lesson.

## 3. Teaching method

### 3.1 Scaffolding levels

| Level | Claude provides | The learner writes | Used for |
|---|---|---|---|
| L1 follow-along | Full code with a line-by-line explanation | Types it and can explain every line | Python syntax or libraries seen for the first time |
| **L2 fill-in** | Function signatures, most of the tests, and 1–3 test scenarios (input, what to assert, test signature) | The scenario tests first, red against the stubs; then the implementation, until all tests are green; then compares it with the reference | **Default** |
| L3 independent | Requirements and acceptance criteria, plus a worked example (test helpers and one complete test) | Design, implementation and tests | The closing lesson of each stage |

- In each lesson the learner writes about 20–40 lines, tests included. If a lesson needs more, it is split.
- Since lesson 0.27 (2026-12-11), L2 includes test writing: copying every test never trained test design, so the first L3 was too big a jump. In L2 the scenario tests are reviewed before the implementation: they must fail for the right reason and catch a deliberately planted bug.
- In L2 the reference implementation is shown only after the learner's tests are green. This prevents copy-paste.

### 3.2 Fixed lesson format

0. **Progress.** The current stage, with every lesson listed by ID, title and status.
1. **Problem.** What this lesson solves, and what goes wrong without it.
2. **Concepts and trade-offs.** The options and their costs, compared with Java/Spring where useful.
3. **Python point.** Only the syntax that appears for the first time in this lesson.
4. **Hands-on.** Done at the lesson's level, L1, L2 or L3.
5. **Verification.** Run the tests and report the result honestly.
6. **Summary.** Includes the recovery point and the commit.
7. **Thinking questions.** Optional. They are never chased.

### 3.3 Definition of done

A lesson is done only when all of the following hold:

- The tests are green, and ruff and Pyright are clean.
- The learner can explain the design and its trade-offs.
- The book page is written and committed together with the code.

## 4. Records and documents

**The repository is the single source of truth. No record may exist only in a chat.**

| Location | Content |
|---|---|
| `README.md` | Current state of the project: current version, how to run it |
| `PLAN.md` | This document |
| `docs/book/` | The book, built with Zensical. One page per lesson, committed with the lesson |
| `docs/adr/` | Architecture decision records, one file per decision |
| `CLAUDE.md` | Collaboration rules for Claude, merged and condensed from the old project's CLAUDE.md and COLLABORATION_RULES |

**Language:**

- The book, `PLAN.md`, `README.md`, the ADRs, code, comments and commit messages are written in **English**.
- In the book, a key term is followed by its Chinese term in parentheses the first time it appears.
- Lessons are taught and discussed in **Chinese** in the chat.

**Structure of the book:**

- **Navigation.** A three-level table of contents: part → stage → lesson. Each lesson shows its status, ✓ done, ● current or ○ not started, and ★ marks a key lesson.
- **Roadmap.** The home page shows the overall progress and a milestone strip from v0 to v9.
- **Lesson pages.** A lesson that has not been learned yet shows only its outline. It becomes a full chapter once the lesson is done.

**Fixed chapter structure:**

1. Problem
2. Concepts and trade-offs
3. Code, including before → after comparisons
4. Python point
5. Pitfalls
6. Recovery point
7. Commit

## 5. Route

Columns:

- **Level:** L1 follow-along, L2 fill-in or L3 independent; see §3.1.
- **★:** a key lesson that must be explainable in an interview.
- **Deliverable:** the test that turns green or the runnable result at the end of the lesson.

### Part I: Application Development

#### Stage 0 — Python and Engineering Foundations → v0

| ID | Title | Deliverable | Level | ★ |
|---|---|---|---|---|
| 0.0a | Toolchain skeleton: uv, ruff, Pyright, pytest | All four gates pass; first commit | L1 | |
| 0.0b | Book skeleton: Zensical, roadmap and lesson outlines | `zensical serve` opens the book | L1 | |
| 0.1 | Modules, packages and imports (src layout) | Cross-package import test passes | L1 | |
| 0.2 | Type hints and Pyright strict, compared with Java's type system | Zero type errors | L1 | |
| 0.3 | Function parameters: positional/keyword, default-value trap, `*args/**kwargs` | Parameter behavior tests | L2 | |
| 0.4 | pytest basics: assertions, discovery, red-green-refactor | First TDD cycle | L1 | ★ |
| 0.5 | dataclasses and value objects: frozen, equality, money as Decimal | `Money` value object tests | L2 | |
| 0.6 | Enum/StrEnum and `match` | Order status enum tests | L2 | |
| 0.7 | Exceptions: custom hierarchy, `raise from`, EAFP vs LBYL | Exception hierarchy tests | L2 | |
| 0.8 | Context managers: `with` and contextlib | Timer context tests | L2 | |
| 0.9 | Iterators, generators and comprehensions | Paging generator tests | L2 | |
| 0.10 | pytest in depth: fixtures (yield), parametrize, monkeypatch | Earlier tests rewritten with parametrize | L2 | |
| 0.11 | Closures and decorators | Retry decorator prototype | L2 | |
| 0.12 | Protocol and ABC: structural vs nominal typing | A port defined as a Protocol, plus a fake | L2 | ★ |
| 0.13 | Pydantic: validation, serialization, and how it splits work with dataclasses | Request model validation tests | L2 | |
| 0.14 | Configuration and secrets: pydantic-settings, `.env`, `.gitignore`, keeping secrets out of Git | Config loading tests (placeholder values only) | L2 | |
| 0.15 | logging: logger hierarchy, formatting, never logging secrets | Log assertion tests | L2 | |
| 0.16 | Concurrency models: GIL, threads, processes, asyncio, compared with Java | No code; a comparison diagram | L1 | ★ |
| 0.17 | async 1: coroutines, `await`, the event loop | First coroutine test | L1 | ★ |
| 0.18 | async 2: `gather` and TaskGroup | Concurrent call tests | L2 | |
| 0.19 | async 3: timeouts and cancellation (`CancelledError`) | Timeout and cancellation tests | L2 | ★ |
| 0.20 | async 4: blocking the event loop, and `to_thread` | Reproduce blocking, then fix it | L2 | |
| 0.21 | Testing async code | Async fixture tests | L2 | |
| 0.22 | httpx: sync/async clients, connection pools, timeouts | HTTP tests with a mock transport | L2 | |
| 0.23 | LLM fundamentals: tokens, context window, sampling, model choice and cost | No code; estimate the cost of one call | L1 | ★ |
| 0.24 | First LLM call (official SDK) | One real call (manual) | L2 | |
| 0.25 | Structured output: constrain output with a Pydantic schema, handle validation failures | Structured parsing tests | L2 | ★ |
| 0.26 | LLM error taxonomy and retries: rate limits, timeouts, exponential backoff with jitter | Retry policy tests | L2 | |
| 0.27 | **v0 wrap-up:** command-line tool | v0 acceptance met | L3 | |

**v0 acceptance:** A command-line question about an order returns structured JSON validated by Pydantic. All tests use a fake LLM with no network access and are green. ruff and Pyright report zero issues.

#### Stage 1 — Your First Agent → v1

| ID | Title | Deliverable | Level | ★ |
|---|---|---|---|---|
| 1.1 | Scenario and domain modeling: orders, shipments, return policy | Domain model tests | L2 | ★ |
| 1.2 | Input validation vs domain invariants: which layer owns what | Invariant tests | L2 | |
| 1.3 | External service port: `LogisticsGateway` | Port plus fake | L2 | |
| 1.4 | httpx adapter: timeouts, retries, mapping external errors to application exceptions | Adapter tests | L2 | ★ |
| 1.5 | `LLMGateway` port: provider-neutral message and response models | Port definition plus type check | L2 | ★ |
| 1.6 | Fake LLM and recording/replaying LLM calls | Deterministic tests | L2 | |
| 1.7 | Provider adapter A | Adapter tests | L2 | |
| 1.8 | How tool calling works: request → tool_use → tool_result round trip | One full round trip with a fake | L1 | ★ |
| 1.9 | Tool definitions: JSON Schema generated from Pydantic | Schema generation tests | L2 | |
| 1.10 | ToolRegistry: registration, lookup, argument validation | Registry tests | L2 | |
| 1.11 | The Agent loop: call → observe → stop | Multi-turn loop tests | L2 | ★ |
| 1.12 | Stop conditions: max steps, token and cost budgets | Budget-exceeded tests | L2 | |
| 1.13 | Tool errors: return them to the model, or abort | Error path tests | L2 | |
| 1.14 | Parallel tool calls | Parallel execution tests | L2 | |
| 1.15 | Prompt design and prompt versioning | Prompt snapshot tests | L2 | |
| 1.16 | Provider adapter B: proving the abstraction holds | Both adapters pass the same tests | L2 | |
| 1.17 | FastAPI basics: ASGI and uvicorn, routes, request/response models, compared with Spring MVC | First endpoint test | L2 | |
| 1.18 | `def` vs `async def` endpoints and the thread pool | Blocking comparison experiment | L1 | ★ |
| 1.19 | Dependency injection and the composition root (`Depends` vs Spring) | Composition root tests | L2 | ★ |
| 1.20 | Lifespan: long-lived resources (never created at import time) | Lifespan tests | L2 | ★ |
| 1.21 | Error contract: exception base classes and fallback mapping; LLM errors as 429/503; no leaking internals | Error mapping tests | L2 | ★ |
| 1.22 | API tests: TestClient and dependency_overrides | API tests | L2 | |
| 1.23 | Streaming output: SSE, and assembling streamed tool calls | Streaming tests | L2 | |
| 1.24 | Conversation history and the context window: truncation and summarization | Truncation tests | L2 | |
| 1.25 | **v1 wrap-up:** read-only customer-service Agent API | v1 acceptance met | L3 | |

**v1 acceptance:** `POST /agent/chat` answers "where is my order?" by looking up the order and then the shipment. At least two LLM providers are supported. All tests use fakes or recorded calls and are green.

**Preparing 1.25.** The wrap-up only combines pieces the learner has already written in an L2 lesson's own tests or code:

| 1.25 asks the learner to write | First written by the learner in |
|---|---|
| Domain rules with boundary tests | 1.1, 1.2 |
| A fake external service (orders, shipments) | 1.3 |
| A scripted fake LLM that records requests | 1.6 |
| One test suite run against two adapters | 1.16 |
| Agent-loop tests: tool call, tool result, final answer | 1.11 |
| A failing tool: returned to the model or aborting | 1.13 |
| Budget and stop-condition tests | 1.12 |
| A composition root with injected settings and fakes | 1.19 |
| Lifespan: creating and closing long-lived clients | 1.20 |
| Mapping errors to HTTP status codes | 1.21 |
| API tests with TestClient and `dependency_overrides` | 1.22 |

#### Stage 2 — RAG and Evals → v2

| ID | Title | Deliverable | Level | ★ |
|---|---|---|---|---|
| 2.1 | Why RAG: context injection vs fine-tuning vs long context | No code; a trade-off table | L1 | |
| 2.2 | Document loading and chunking strategies | Chunking tests | L2 | |
| 2.3 | Embeddings: how they work and how to call them | Embedding adapter | L2 | |
| 2.4 | Similarity search: a hand-written in-memory version | Retrieval tests | L2 | |
| 2.5 | `VectorStore` port | Port plus in-memory implementation | L2 | |
| 2.6 | Retrieval as a tool vs up-front retrieval | Comparison tests | L2 | |
| 2.7 | Hybrid search and reranking | Retrieval quality comparison | L2 | |
| 2.8 | Citations and traceability | Answer-with-sources tests | L2 | |
| 2.9 | Injection risk in retrieved content (intro to indirect prompt injection) | Injection case tests | L2 | ★ |
| 2.10 | Why evals, and designing an eval set | Golden dataset v1 | L1 | ★ |
| 2.11 | Eval harness: deterministic assertions (tool choice, arguments) | Harness runs end to end | L2 | ★ |
| 2.12 | LLM-as-judge and its biases | Judge evaluation | L2 | |
| 2.13 | RAG metrics: recall and faithfulness | Metrics report | L2 | |
| 2.14 | Evals in CI: thresholds, cost regression, record/replay | Eval job in CI | L2 | |
| 2.15 | Online feedback and production evals: user feedback, sampled re-evaluation | Feedback endpoint | L2 | |
| 2.16 | **v2 wrap-up** | v2 acceptance met | L3 | |

**v2 acceptance:** The Agent decides return eligibility from the policy documents and cites its sources. The eval report meets the agreed threshold and runs automatically in CI.

#### Stage 3 — MCP → v3

| ID | Title | Deliverable | Level | ★ |
|---|---|---|---|---|
| 3.1 | MCP concepts: host, client, server; tools, resources, prompts | No code; an architecture diagram | L1 | ★ |
| 3.2 | Transports: stdio and Streamable HTTP | One successful handshake | L1 | |
| 3.3 | Connecting to an existing MCP server as a client | Integration test | L2 | |
| 3.4 | Feeding dynamically discovered tools into the ToolRegistry | Dynamic registration tests | L2 | |
| 3.5 | Exposing the order tools as an MCP server | Server tests | L2 | ★ |
| 3.6 | The resources and prompts primitives | Primitive tests | L2 | |
| 3.7 | MCP security: schemas, tool descriptions and hints cannot be trusted | Defense tests | L2 | ★ |
| 3.8 | Authentication for remote MCP (OAuth) | Auth flow demo | L1 | |
| 3.9 | Testing MCP: contract tests and a fake server | Contract tests | L2 | |
| 3.10 | **v3 wrap-up** | v3 acceptance met | L3 | |

**v3 acceptance:** The Agent can plug in external tools through MCP, and an external MCP client can call the order tools.

> Note: MCP protocol details follow the official specification as of the lesson date and are verified before teaching.

### Part II: Productionization

#### Stage 4 — Durable Runs and Human Approval → v4

| ID | Title | Deliverable | Level | ★ |
|---|---|---|---|---|
| 4.1 | Local MySQL 8.4 LTS with Docker Compose | Database reachable | L1 | |
| 4.2 | SQLAlchemy 2.0: engine, connection, session, compared with JPA | Session experiments | L1 | ★ |
| 4.3 | ORM mapping: separate domain and ORM models, mappers | Mapping tests | L2 | |
| 4.4 | Alembic migrations | First migration | L2 | |
| 4.5 | Database constraints and ID strategy (auto-increment, UUID, business numbers) | Constraint tests | L2 | |
| 4.6 | Repository port and implementation; constraint violations mapped to domain exceptions | Repository tests | L2 | |
| 4.7 | Paging, filtering and sorting | Query tests | L2 | |
| 4.8 | Unit of Work and transaction boundaries (no re-entry) | UoW tests, including re-entry rejection | L2 | ★ |
| 4.9 | Test database: testcontainers (MySQL) and isolation strategy | Integration test infrastructure | L2 | |
| 4.10 | Contract tests: fake and real implementation share one test suite | Parameterized contract tests | L2 | ★ |
| 4.11 | Sync or async MySQL driver (PyMySQL / asyncmy): trade-offs and choice | ADR | L1 | |
| 4.12 | Vector store choice and a persistent adapter (Qdrant; compared with the state of MySQL's VECTOR type) | Contract tests green | L2 | |
| 4.13 | Agent run model and state machine | State transition tests | L2 | ★ |
| 4.14 | Checkpoint: serializing Agent state | Serialization tests | L2 | |
| 4.15 | Checkpoint schema versioning and migration | Loading old-version data | L2 | |
| 4.16 | Resume: continuing a run from a checkpoint | Resume tests | L2 | ★ |
| 4.17 | Long-term memory: per-user memory across sessions | Memory tests | L2 | |
| 4.18 | Human approval 1: interrupting and waiting for approval | Interrupt tests | L2 | ★ |
| 4.19 | Human approval 2: approval API, conflicting decisions, approval records | Approval API tests | L2 | |
| 4.20 | Refund tool: executes only after approval (not yet reliable) | Refund flow tests | L2 | |
| 4.21 | **v4 wrap-up** | v4 acceptance met | L3 | |

**v4 acceptance:** A refund above the threshold pauses the run until a human approves it. After a process restart the run resumes from its checkpoint. Integration tests run against a real database container.

#### Stage 5 — Side-Effect Reliability → v5

This stage is the core of the interview story.

| ID | Title | Deliverable | Level | ★ |
|---|---|---|---|---|
| 5.1 | Failure model: a timeout is not a failure; at-most-once, at-least-once, effectively-once | No code; failure timeline diagrams | L1 | ★ |
| 5.2 | Checkpoints vs idempotency | No code; counter-examples | L1 | |
| 5.3 | Tool-call identity: stable execution keys and intent fingerprints | Fingerprint tests | L2 | ★ |
| 5.4 | Execution ledger: table design and store | Store tests | L2 | |
| 5.5 | Validate arguments before the claim | Invalid arguments create no claim | L2 | |
| 5.6 | Claim → execute → record → replay | Replay tests | L2 | ★ |
| 5.7 | Execution state machine: STARTED/SUCCEEDED/FAILED/UNKNOWN; exceptions must not leave STARTED | State tests | L2 | ★ |
| 5.8 | Passing idempotency keys downstream (gateways must not drop them) | Propagation tests | L2 | ★ |
| 5.9 | Reconciliation: query the downstream truth to resolve UNKNOWN | Reconciliation tests | L2 | ★ |
| 5.10 | Classifying retryable errors, and retry policy | Retry tests | L2 | |
| 5.11 | Compensation: when a refund cannot be undone (intro to sagas, human intervention) | Compensation flow tests | L2 | |
| 5.12 | Optimistic locking: version column and lost updates | Concurrent update tests | L2 | ★ |
| 5.13 | Concurrent claim tests on a real database | Concurrency tests | L2 | |
| 5.14 | Transactional outbox: notifications are never lost | Outbox tests | L2 | ★ |
| 5.15 | Outbox relay and idempotent consumers | Relay tests | L2 | |
| 5.16 | Stuck runs: detection and single-process recovery | Recovery tests | L2 | |
| 5.17 | Fault-injection tests: crash points and timeouts | Fault matrix tests | L2 | |
| 5.18 | **v5 wrap-up** | v5 acceptance met | L3 | |

**v5 acceptance:** Fault-injection tests cover the scenarios below, and in every one there is no double refund, no missed refund and no duplicate notification:

- duplicate requests;
- downstream succeeded but the response timed out;
- the process crashed mid-execution;
- concurrent updates to the same order.

#### Stage 6 — Observability and Security → v6

| ID | Title | Deliverable | Level | ★ |
|---|---|---|---|---|
| 6.1 | Structured logging and correlation IDs: middleware and `contextvars` | Log tests | L2 | |
| 6.2 | OpenTelemetry 1: traces and spans, local Jaeger | First trace visible | L1 | |
| 6.3 | OpenTelemetry 2: auto-instrumenting FastAPI and httpx | Cross-service trace | L2 | |
| 6.4 | OpenTelemetry 3: spans for LLM and tool calls (GenAI semantic conventions) | Agent trace tree | L2 | ★ |
| 6.5 | Metrics: latency, tokens, cost, tool success rate | Metrics dashboard | L2 | |
| 6.6 | Audit events | Audit tests | L2 | |
| 6.7 | Authentication: API keys and JWT | Auth tests | L2 | |
| 6.8 | Authorization: restricting tools by user or role | Authorization tests | L2 | |
| 6.9 | Layered defenses against prompt injection | Injection test set | L2 | ★ |
| 6.10 | Output guardrails and PII redaction | Redaction tests | L2 | |
| 6.11 | Rate limiting and quotas | Rate-limit tests | L2 | |
| 6.12 | **v6 wrap-up** | v6 acceptance met | L3 | |

**v6 acceptance:** One Agent run can be traced through every LLM call and tool call, and the cost of each run is visible. Every case in the injection test set is blocked or safely degraded.

### Part III: Platform and Architecture

#### Stage 7 — Distributed Execution → v7

| ID | Title | Deliverable | Level | ★ |
|---|---|---|---|---|
| 7.1 | Moving runs out of the request thread: the async run API | API tests | L1 | |
| 7.2 | Choosing a queue: database queue, Redis, RabbitMQ | ADR | L1 | |
| 7.3 | Claiming jobs from the database with `SKIP LOCKED` | Concurrent claim tests | L2 | ★ |
| 7.4 | Worker process and reusing the composition root | Worker tests | L2 | |
| 7.5 | Delivery semantics and duplicate consumption | Duplicate consumption tests | L2 | |
| 7.6 | Leases and heartbeats: taking over from crashed workers | Takeover tests | L2 | ★ |
| 7.7 | Pushing run events: subscribing over SSE | Subscription tests | L2 | |
| 7.8 | Protobuf contract design and versioning | Contract files | L2 | |
| 7.9 | Downstream refund service (gRPC server) | Service tests | L2 | |
| 7.10 | gRPC client: channel lifecycle and deadlines (wrapping generated stubs in a Protocol) | Client tests | L2 | ★ |
| 7.11 | Downstream deduplication table and replay | Deduplication tests | L2 | ★ |
| 7.12 | Downstream succeeded but the response timed out: end-to-end reconciliation | End-to-end tests | L2 | ★ |
| 7.13 | Circuit breakers and bulkheads | Circuit breaker tests | L2 | |
| 7.14 | Robust cancellation of a running run | Cancellation tests | L2 | |
| 7.15 | Graceful shutdown: draining in-flight runs | Shutdown tests | L2 | |
| 7.16 | **v7 wrap-up** | v7 acceptance met | L3 | |

**v7 acceptance:** The API, the worker and the refund service run as three separate processes. Killing any one of them still lets every run converge, with no duplicate refunds.

#### Stage 8 — Platform → v8

| ID | Title | Deliverable | Level | ★ |
|---|---|---|---|---|
| 8.1 | Multi-agent patterns: supervisor and handoff | No code; a comparison table | L1 | |
| 8.2 | Multi-agent implementation: triage agent plus refund specialist | Collaboration tests | L2 | |
| 8.3 | Tool governance: registry, versions, permissions | Governance tests | L2 | |
| 8.4 | MCP gateway: authentication, allow-lists, auditing | Gateway tests | L2 | ★ |
| 8.5 | Multi-tenancy: data isolation and quotas | Isolation tests | L2 | |
| 8.6 | Model routing and fallback | Fallback tests | L2 | |
| 8.7 | Caching: prompt caching and semantic caching | Hit-rate tests | L2 | |
| 8.8 | Dockerfile, images and the uvicorn process model | Image runs | L2 | |
| 8.9 | CI with GitHub Actions: tests, evals, images | Pipeline green | L2 | |
| 8.10 | Health checks and readiness probes | Probe tests | L2 | |
| 8.11 | Kubernetes 1: Deployment, Service, ConfigMap, Secret | Deployed to a local cluster | L2 | |
| 8.12 | Kubernetes 2: scaling workers horizontally, HPA | Scaling demo | L2 | |
| 8.13 | Load testing: throughput, latency, cost | Load test report | L2 | |
| 8.14 | **v8 wrap-up** | v8 acceptance met | L3 | |

**v8 acceptance:** The system runs on a local Kubernetes cluster. Multiple agents collaborate, and every tool call goes through the MCP gateway. A load test report exists.

#### Stage 9 — Framework Comparison and Wrap-up → v9

| ID | Title | Deliverable | Level | ★ |
|---|---|---|---|---|
| 9.1 | LangGraph 1: rebuilding the Agent loop with LangGraph | Comparison implementation | L2 | ★ |
| 9.2 | LangGraph 2: checkpoints and interrupts compared | Comparison notes | L2 | |
| 9.3 | Temporal: durable execution compared with the execution ledger | Comparison notes | L1 | ★ |
| 9.4 | How to choose a framework | ADR | L1 | |
| 9.5 | Architecture overview and ADR review | Architecture document | L3 | |
| 9.6 | Resume "can claim / cannot claim" list | The list | L3 | ★ |
| 9.7 | Rehearsing the deep interview stories | Three story scripts | L3 | ★ |
| 9.8 | Demo script and **v9 wrap-up** | v9 acceptance met | L3 | |
| 9.9 | Choosing your own Agent project | Proposal document | L3 | |

**v9 acceptance:** The demo can be given from the script in 10 minutes. Every item on the claim list maps to specific code and tests.

### Lesson count

| Stage | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Lessons | 29 | 25 | 16 | 10 | 21 | 18 | 12 | 16 | 14 | 9 | **170** |

**Electives (not in the main line):** multimodal input, the A2A protocol, code-execution sandboxes, local models (Ollama), fine-tuning, voice, computer use, Kafka.

## 6. Single source of progress

- Progress lives only in the front matter of each lesson page: `status`, `star`, `level` and `commit`.
- The book's navigation and the roadmap page are generated from these fields by `tools/book.py sync`.
- Status is not recorded anywhere else.

## 7. Git workflow

- **Branches.** One branch per stage, for example `stage-0-python`, and one commit per lesson.
- **Stage close.** At the end of a stage, open a PR; after the merge, tag `vN`.
- **Green tests.** Every commit has a green test suite. If that is impossible, the commit message says why.
- **Authorization.** Commits, pushes, PRs and merges happen only when the learner explicitly asks.

## 8. Technical decisions (confirmed 2026-12-05)

| Topic | Decision | Reason |
|---|---|---|
| Database | MySQL 8.4 LTS | The learner knows it deeply. Business data, the execution ledger, the outbox and the job queue (`SKIP LOCKED`, available since MySQL 8.0) all live in MySQL |
| Vector store | A separate vector store (Qdrant recommended) behind a `VectorStore` port | Vector search in MySQL Community Edition is limited; verify the details against the official docs in lesson 4.12. The cost is one more piece of infrastructure, which is also practice for ports and adapters |
| LLM providers | Two providers behind an `LLMGateway` port | Proves the abstraction. Which providers and models is decided in lesson 0.24, not hard-coded now |
| Queue | MySQL table queue (`SKIP LOCKED`) first, then compared with RabbitMQ | One less piece of infrastructure; RabbitMQ is familiar and serves as the comparison |
| Repository name | `agent-runtime-lab` | |
| Book | Zensical | The successor of Material for MkDocs, which left its maintenance window on 2026-11-05 |
| Language | English for the repository and the book; Chinese in the chat | Single source for titles; resume and GitHub audience |
| CLAUDE.md | Merged and condensed from the old CLAUDE.md and COLLABORATION_RULES | Hard rules kept; lesson format updated to this plan |
| Lesson 0.0 | Typed by the learner at L1 | The toolchain is learning material too |

---

## Appendix A: Coverage of the old curriculum

Sources checked:

- the old repository's `ROADMAP.md`;
- the old repository's `LEARNING_HISTORY.md`;
- the 136 knowledge points of the old knowledge-map artifact.

| Old ID | Old topic | New lessons |
|---|---|---|
| 1 / 2 / 4.5–4.6 | Closed or missing records | Covered by Stage 0 |
| 3A | Python OOP and domain modeling | 0.5, 0.6, 1.1 |
| 3B | Python engineering basics | 0.0a–0.4 |
| 4.7 | API schema and domain boundary | 1.17 |
| 5.1 | POST and Pydantic request validation | 0.13, 1.17 |
| 5.2 | API validation vs domain validation | 1.2 |
| 5.3 | HTTPException | 1.21 |
| 5.4 | Domain exception mapping | 1.21 |
| 5.5 | Dependency injection | 1.19 |
| 5.6 | Repository pattern | 4.6 |
| 6.1 | SQLAlchemy compared with JPA | 4.2 |
| 6.2 | Domain model vs ORM model | 4.3 |
| 6.3 | Docker database and engine | 4.1, 4.2 |
| 6.4 | ORM and Alembic | 4.4 |
| 6.5 / 6.6 | Session, CRUD, repository implementation | 4.2, 4.6 |
| 6.7 / 6.8 / 6.9 | Transactions, UoW, composition root, request-scoped integration | 4.8, 1.19 |
| 6.10 | Layered testing | 1.22, 4.9, 4.10 |
| 7.1 | APIRouter | 1.17 |
| 7.2 | Composition root and dependency boundaries | 1.19 |
| 7.3 | Configuration | 0.14 |
| 7.4 | Lifespan and resource lifecycle | 1.20 |
| 7.5 | API error contract | 1.21 |
| 7.6 / 7.7 | Database constraints, ID strategy | 4.5 |
| 7.8 | Paging, filtering, sorting | 4.7 |
| 7.9 | Logging and request context | 0.15, 6.1 |
| 7.10 | Testing and final verification | 1.25 |
| 8.1 / 8.2 | async/await, def vs async def | 0.17, 1.18 |
| 8.3–8.5 | External service port, HTTPX adapter, client lifecycle | 1.3, 1.4, 1.20 |
| 8.6–8.8 | Timeouts, retries with backoff and jitter, external error mapping | 0.22, 0.26, 1.4 |
| 8.9 / 8.10 | Concurrency, testing | 0.18, 1.14, 0.21 |
| 9.1–9.4 | LLM architecture, port, adapter, lifecycle | 0.23, 1.5, 1.7, 1.20 |
| 9.5 / 9.7 | Messages, roles, prompts and prompt management | 0.24, 1.15 |
| 9.6 | Structured output | 0.25 |
| 9.8 | LLM timeouts, retries and errors | 0.26 |
| 9.9 | Tokens, cost and latency | 0.23, 1.12, 6.5 |
| 9.10 | Streaming output | 1.23 |
| 9.11 | Tool / function calling | 1.8 |
| 9.12–9.14 | Application boundary, testing, OrderAssistant | 1.5, 1.6, 1.11 |
| 10.1 / 10.4 | Agent loop | 1.11 |
| 10.2 | Agent state | 1.11, 4.13 |
| 10.3 | Tool registry and executor | 1.10 |
| 10.5 | Max steps and stop conditions | 1.12 |
| 10.6 | Multiple tools | 1.14 |
| 10.7 | Side-effecting tools and human approval | 4.18–4.20 |
| 10.8 | Tool errors and recovery | 1.13 |
| 10.9 | Conversation history | 1.24 |
| 10.10 | Streaming | 1.23 |
| 10.11 | Observability and tracing | 6.2–6.4 |
| 10.12 | Persistence and checkpoints | 4.14, 4.16 |
| 10.13 | Agent testing | 1.6, 2.11 |
| 10.14 | Complete order Agent API | 1.25 |
| 11.1 | Checkpoints vs idempotency | 5.2 |
| 11.2 / 11.4 | Execution ledger, database model and store | 5.4 |
| 11.3 | Idempotency keys and intent fingerprints | 5.3, 5.8 |
| 11.5 / 11.6 | Claim, execute, record, replay; executor integration | 5.6 |
| 11.6f | Fixing stale tests | Not migrated; became a rule: every commit is green |
| 11.7a/b | gRPC gateway, config switch, channel lifecycle | 7.10, 1.19, 1.20 |
| 11.8a | Validating arguments before the claim | 5.5 |
| 11.8b | Execution state machine: UNKNOWN and FAILED | 5.7 |
| 11.8c | Concurrent claim tests on a real database | 5.13 |
| 11.9a | Minimal downstream gRPC service | 7.9 |
| 11.9b | Downstream deduplication table and replay | 7.11 |
| 11.9c | Downstream success, response timeout, reconciliation | 7.12, 5.9 |
| 11.10a/b | Stuck-run detection, leases, single-process recovery | 5.16, 7.6 |
| 11.11a/b | Retry policy | 5.10 |
| 11.12 | Audit events and structured logging | 6.6, 6.1 |
| 11.13a/b | Failure and concurrency tests | 5.17, 5.13 |
| 11.14 | Robust cancellation | 7.14 |
| 11.15 | Day 11 summary and resume list | 9.6 |
| D12 | SSE, async runs, workers, SKIP LOCKED, heartbeats | 1.23, 7.7, 7.1, 7.4, 7.3, 7.6 |
| D13 | Chunking, embeddings, vector store, retrieval tool, citations, injection risk in retrieved content | 2.2, 2.3, 2.5, 4.12, 2.6, 2.8, 2.9 |
| D14 | Token budget, summarization, long-term memory | 1.12, 1.24, 4.17 |
| D15 | MCP server, MCP client, schema from Pydantic | 3.5, 3.3, 1.9 |
| D16 | Golden dataset, eval harness, LLM-as-judge, record/replay, cost regression | 2.10, 2.11, 2.12, 1.6, 2.14 |
| D17 | OpenTelemetry traces, metrics, LLM cost and latency | 6.2–6.4, 6.5 |
| D18 | AuthN/AuthZ, multi-tenancy, tool allow-lists, prompt injection, PII, approval records | 6.7, 6.8, 8.5, 8.3, 6.9, 6.10, 4.19 |
| D19 | Multi-agent and workflow orchestration | 8.1, 8.2 |
| D20 | Rebuilding with LangGraph, trade-offs | 9.1, 9.2, 9.4 |
| D21 | Docker Compose, CI, health checks, graceful shutdown, load testing | 4.1, 8.8, 8.9, 8.10, 7.15, 8.13 |
| D22 | Interview material, starting an own project | 9.6, 9.7, 9.9 |

**Result:** Every topic of the old curriculum maps to a new lesson. The only exception is 11.6f (fixing stale tests), which became a rule instead.

## Appendix B: Pitfalls from the previous round → new lessons

| Problem in the old project | Addressed in |
|---|---|
| Tool arguments validated after the claim | 5.5 |
| Tool exceptions left executions in STARTED; nothing ever wrote UNKNOWN | 5.7 |
| The local gateway ignored the idempotency key | 5.8 |
| Error mapping looked up exact types, had no exception base class, and turned LLM errors into 500 | 1.21 |
| `message=str(exc)` could leak upstream internals | 1.21, 6.10 |
| The database engine was created at import time, outside the lifespan | 1.20 |
| Sync dependencies ran in the thread pool | 1.18 |
| UoW re-entry (nested `with uow` in `cancel_order`) | 4.8 |
| Fakes shared references and drifted from the real implementation, making tests falsely green | 4.10 |
| No concurrency control; lost updates possible | 5.12 |
| `.env` accidentally deleted; secret handling | 0.14 |
| A newline in the test database URL; unclear environment variable dependencies | 4.9 |
| Generated gRPC stubs conflicted with Pylance types | 7.10 |
| Learning records lived outside the repository and were permanently lost | §4 rule: one book page per lesson, committed with it |
| 13 stale tests accumulated | §7 rule: every commit is green |

## Appendix C: Commonly missed topics

| Topic | Where |
|---|---|
| GIL and concurrency models compared | 0.16 |
| Blocking the event loop | 0.20, 1.18 |
| Testing async code | 0.21 |
| Checkpoint schema versioning | 4.15 |
| Compensation and sagas | 5.11 |
| Parallel tool calls | 1.14 |
| Assembling streamed tool calls | 1.23 |
| Per-run token and cost budgets | 1.12 |
| Prompt versioning | 1.15 |
| Online feedback and production evals | 2.15 |
| Authentication for remote MCP | 3.8 |
| Indirect prompt injection | 2.9, 6.9 |
| Long-term memory | 4.17 |
| Model routing and fallback | 8.6 |
| Caching | 8.7 |
| Load testing | 8.13 |
| ASGI and the uvicorn server | 1.17 |
| Middleware and request context with `contextvars` | 6.1 |
| Production process model: uvicorn workers and the GIL | 8.8 |
