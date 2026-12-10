"""A first, direct call to Claude through the official Anthropic SDK."""

from dataclasses import dataclass
from typing import Final

import anthropic
import httpx2
from pydantic import BaseModel, SecretStr, ValidationError

CLAUDE_API_URL: Final = "https://api.anthropic.com"


class StructuredOutputError(Exception):
    """The model's answer could not be turned into the requested schema."""

    stop_reason: str | None
    raw_text: str

    def __init__(self, message: str, *, stop_reason: str | None, raw_text: str) -> None:
        super().__init__(message)
        self.stop_reason = stop_reason
        self.raw_text = raw_text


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
        _text_of(message),
        stop_reason=message.stop_reason,
        input_tokens=message.usage.input_tokens,
        output_tokens=message.usage.output_tokens,
    )


async def ask_structured[T: BaseModel](
    client: anthropic.AsyncAnthropic,
    question: str,
    *,
    schema: type[T],
    model: str,
    system: str,
    max_tokens: int,
) -> T:
    message = await client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": question}],
        output_config={
            "format": {
                "type": "json_schema",
                "schema": anthropic.transform_schema(schema),
            }
        },
    )
    raw_text = _text_of(message)

    if message.stop_reason != "end_turn":
        raise StructuredOutputError(
            message=(
                f"the model stopped with {message.stop_reason!r} before a full answer"
            ),
            stop_reason=message.stop_reason,
            raw_text=raw_text,
        )
    try:
        return schema.model_validate_json(raw_text)
    except ValidationError as exc:
        raise StructuredOutputError(
            message=f"the answer does not match {schema.__name__}",
            stop_reason=message.stop_reason,
            raw_text=raw_text,
        ) from exc


def _text_of(message: anthropic.types.Message) -> str:
    return "".join(block.text for block in message.content if block.type == "text")
