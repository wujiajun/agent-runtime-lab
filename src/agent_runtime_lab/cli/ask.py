"""Ask Claude one question from the command line: a manual, real, paid call."""

import asyncio
import sys
from typing import Final

from agent_runtime_lab.adapters.claude import ask, make_claude_client
from agent_runtime_lab.config import load_settings

SYSTEM_PROMPT: Final = (
    "You are a customer-service agent for an online shop. "
    "Answer in at most three sentences."
)
TIMEOUT_SECONDS: Final = 60.0
MAX_RETRIES: Final = 2  # the SDK default, written down; lesson 0.26 owns retries
MAX_TOKENS: Final = 4096  # the worst case: 4,096 output tokens


async def run(question: str) -> None:
    settings = load_settings()
    async with make_claude_client(
        settings.llm_api_key, timeout_seconds=TIMEOUT_SECONDS, max_retries=MAX_RETRIES
    ) as client:
        reply = await ask(
            client,
            question,
            model=settings.llm_model,
            system=SYSTEM_PROMPT,
            max_tokens=MAX_TOKENS,
        )
    print(reply.text)
    print(
        f"[{reply.stop_reason}] input {reply.input_tokens} tokens, "
        f"output {reply.output_tokens} tokens",
        file=sys.stderr,
    )


def main() -> None:
    question = " ".join(sys.argv[1:]) or "Where is my order?"
    asyncio.run(run(question))


if __name__ == "__main__":
    main()
