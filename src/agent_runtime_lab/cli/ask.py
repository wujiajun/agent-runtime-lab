"""Ask Claude one question from the command line: a manual, real, paid call."""

import asyncio
import sys
from typing import Final

from agent_runtime_lab.adapters.claude import (
    ask_structured,
    classify,
    make_claude_client,
    retry_delay,
)
from agent_runtime_lab.application.answers import SupportAnswer
from agent_runtime_lab.backoff import call_with_retries
from agent_runtime_lab.config import load_settings

SYSTEM_PROMPT: Final = (
    "You are a customer-service agent for an online shop. "
    "Classify the customer's message and write a reply of at most three sentences. "
    "You cannot see orders, refunds or policies: never promise a refund, "
    "a replacement or a date; set needs_human when someone must act."
)
TIMEOUT_SECONDS: Final = 60.0
ATTEMPTS: Final = 3  # our retry policy owns retries; the SDK makes one attempt each
MAX_TOKENS: Final = 4096  # the worst case: 4,096 output tokens


async def run(question: str) -> int:
    settings = load_settings()
    async with make_claude_client(
        settings.llm_api_key, timeout_seconds=TIMEOUT_SECONDS, max_retries=0
    ) as client:
        try:
            answer = await call_with_retries(
                lambda: ask_structured(
                    client,
                    question,
                    schema=SupportAnswer,
                    model=settings.llm_model,
                    system=SYSTEM_PROMPT,
                    max_tokens=MAX_TOKENS,
                ),
                attempts=ATTEMPTS,
                retry_delay=retry_delay,
            )
        except Exception as error:
            failure = classify(error)
            if failure is None:
                raise
            print(f"no answer ({failure}): {error}", file=sys.stderr)
            return 1
    print(answer.model_dump_json(indent=2))
    return 0


def main() -> None:
    question = " ".join(sys.argv[1:]) or "Where is my order?"
    sys.exit(asyncio.run(run(question)))


if __name__ == "__main__":
    main()
