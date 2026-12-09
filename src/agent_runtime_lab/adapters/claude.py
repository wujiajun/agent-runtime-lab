"""A first, direct call to Claude through the official Anthropic SDK."""

from dataclasses import dataclass
from typing import Final

import anthropic
import httpx2
from pydantic import SecretStr

CLAUDE_API_URL: Final = "https://api.anthropic.com"


@dataclass(frozen=True)
class LLMReply:
    """What one call returned: the text, why it stopped, and what it cost."""

    text: str
    stop_reason: str | None
    input_tokens: int
    output_tokens: int


def make_claude_client(
    api_key: SecretStr,
    *,
    timeout_seconds: float,
    max_retries: int,
    http_client: httpx2.AsyncClient | None = None,
) -> anthropic.AsyncAnthropic:
    return anthropic.AsyncAnthropic(
        api_key=api_key.get_secret_value(),
        base_url=CLAUDE_API_URL,
        timeout=timeout_seconds,
        max_retries=max_retries,
        http_client=http_client,
    )


async def ask(
    client: anthropic.AsyncAnthropic,
    question: str,
    *,
    model: str,
    system: str,
    max_tokens: int,
) -> LLMReply:
    message = await client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": question}],
    )

    return LLMReply(
        "".join(block.text for block in message.content if block.type == "text"),
        stop_reason=message.stop_reason,
        input_tokens=message.usage.input_tokens,
        output_tokens=message.usage.output_tokens,
    )
