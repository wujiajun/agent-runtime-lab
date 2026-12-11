"""A first, direct call to Claude through the official Anthropic SDK."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Final

import anthropic
import httpx2
from pydantic import BaseModel, SecretStr, ValidationError

from agent_runtime_lab.backoff import full_jitter

CLAUDE_API_URL: Final = "https://api.anthropic.com"
RETRY_BASE_SECONDS: Final = 0.5
RETRY_CAP_SECONDS: Final = 8.0
MAX_RETRY_AFTER_SECONDS: Final = 30.0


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


class LLMFailure(StrEnum):
    """Why an LLM call failed, in the terms a retry decision needs."""

    TRANSIENT = "transient"  # rate limit, overload, server error, network, timeout
    BAD_REQUEST = "bad_request"  # our request is wrong; the same request fails again
    NOT_ALLOWED = "not_allowed"  # key, permission, billing, spend cap: a person acts
    BAD_OUTPUT = "bad_output"  # a finished answer that breaks the schema
    INCOMPLETE = "incomplete"  # cut off before the end
    REFUSED = "refused"  # declined by the safety classifier


def classify(error: Exception) -> LLMFailure | None:
    """The failure kind of ``error``, or None when it is not an LLM failure."""
    match error:
        case (
            anthropic.EnforcedSpendLimitReachedError()
            | anthropic.ContractSpendLimitReachedError()
            | anthropic.AuthenticationError()
            | anthropic.PermissionDeniedError()
            | anthropic.PaymentRequiredError()
        ):
            return LLMFailure.NOT_ALLOWED
        case (
            anthropic.RateLimitError()
            | anthropic.InternalServerError()
            | anthropic.APIConnectionError()
        ):
            return LLMFailure.TRANSIENT
        case StructuredOutputError(stop_reason="end_turn"):
            return LLMFailure.BAD_OUTPUT
        case StructuredOutputError(stop_reason="refusal"):
            return LLMFailure.REFUSED
        case StructuredOutputError():
            return LLMFailure.INCOMPLETE
        case anthropic.APIStatusError():
            return LLMFailure.BAD_REQUEST
        case _:
            return None


def retry_after_seconds(error: Exception) -> float | None:
    """The server's ``retry-after`` header in seconds, if the error carries one."""
    if not isinstance(error, anthropic.APIStatusError):
        return None
    raw = error.response.headers.get("retry-after")
    if raw is None:
        return None
    try:
        return float(raw)
    except ValueError:
        return None


def retry_delay(error: Exception, attempt: int) -> float | None:
    """The retry policy for Claude calls: seconds to wait, or None to give up."""
    match classify(error):
        case LLMFailure.TRANSIENT:
            delay = retry_after_seconds(error)
            if delay is None:
                return full_jitter(
                    attempt, base=RETRY_BASE_SECONDS, cap=RETRY_CAP_SECONDS
                )
            elif delay <= MAX_RETRY_AFTER_SECONDS:
                return delay
            else:
                return None
        case LLMFailure.BAD_OUTPUT:
            return 0.0
        case _:
            return None
