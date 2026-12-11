# agent-runtime-lab

A learning path from Agent application development to Agent platform
architecture, built as a production-oriented reference implementation: an
after-sales customer-service Agent that grows into an Agent platform, version
by version (v0–v9).

A demo that works but cannot recover from failures, prevent duplicate side
effects, or be tested reliably does not count as done.

- `PLAN.md`: the curriculum, stage by stage, with each version's acceptance
  criteria.
- `docs/book/`: one chapter per lesson (problem, trade-offs, hands-on,
  verification, pitfalls).
- `docs/adr/`: architecture decisions.

## Status

**v0, Python and engineering foundations: done.** A command-line tool asks
Claude one question about an order and prints a structured answer validated by
a Pydantic schema. Failures are classified, and transient ones are retried with
full-jitter backoff. All tests run against a fake LLM, and a guard fails any
test that opens a real network connection.

Next: v1, a read-only customer-service Agent API (stage 1).

## Requirements

- Python 3.12
- [uv](https://docs.astral.sh/uv/)
- An Anthropic API key, for the command-line tool only. The tests never call
  the API.

## Setup

```bash
uv sync
cp .env.example .env
```

Then edit `.env` and set at least `ARL_LLM_API_KEY` and `ARL_LLM_MODEL`.
`.env` holds secrets and is never committed. Any setting can also come from an
environment variable of the same name, which wins over `.env`.

## Checks

Every commit passes all four:

```bash
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
uv run pyright
```

Pyright runs in strict mode.

## Command-line tool

```bash
uv run python -m agent_runtime_lab.cli.ask "Where is my order ORD-1001?"
```

The answer is printed to stdout as JSON, so it can be piped:

```bash
uv run python -m agent_runtime_lab.cli.ask "Where is my order ORD-1001?" | jq .intent
```

| Exit code | Meaning | Output |
|---|---|---|
| 0 | An answer | JSON on stdout |
| 1 | No answer: the LLM call failed, after retries where a retry can help | `no answer (<failure>): <error>` on stderr |
| 2 | No question given | `usage: ...` on stderr |

Each run is a real, paid API call.

## The book

```bash
uv run zensical serve
```

Then open the address it prints.
