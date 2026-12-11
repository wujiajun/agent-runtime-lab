import json
from collections.abc import Callable
from typing import Any, Literal

import anthropic
import httpx2
import pytest
from pydantic import BaseModel, ConfigDict, Field, SecretStr, ValidationError

from agent_runtime_lab.adapters.claude import (
    LLMFailure,
    LLMReply,
    StructuredOutputError,
    ask,
    ask_structured,
    classify,
    make_claude_client,
    retry_delay,
)

KEY = SecretStr("test-key-123")
MODEL = "claude-test-model"

Handler = Callable[[httpx2.Request], httpx2.Response]


def client_with(handler: Handler) -> anthropic.AsyncAnthropic:
    """A real SDK client whose HTTP traffic goes to ``handler``, not the network."""
    http_client = httpx2.AsyncClient(transport=httpx2.MockTransport(handler))
    return make_claude_client(
        KEY, timeout_seconds=5.0, max_retries=0, http_client=http_client
    )


def message_json(
    content: list[dict[str, Any]],
    *,
    stop_reason: str = "end_turn",
    input_tokens: int = 12,
    output_tokens: int = 34,
) -> dict[str, Any]:
    """A Messages API response body, in the shape the API documents."""
    return {
        "id": "msg_test",
        "type": "message",
        "role": "assistant",
        "model": MODEL,
        "content": content,
        "stop_reason": stop_reason,
        "stop_sequence": None,
        "usage": {"input_tokens": input_tokens, "output_tokens": output_tokens},
    }


def reply_with(body: dict[str, Any]) -> Handler:
    return lambda request: httpx2.Response(200, json=body)


@pytest.mark.asyncio
async def test_the_request_carries_model_system_and_one_user_message() -> None:
    sent: list[httpx2.Request] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        sent.append(request)
        return httpx2.Response(200, json=message_json([{"type": "text", "text": "ok"}]))

    await ask(
        client_with(handler),
        "Where is my order?",
        model=MODEL,
        system="You are a support agent.",
        max_tokens=256,
    )

    [request] = sent
    assert request.method == "POST"
    assert request.url.path == "/v1/messages"
    body = json.loads(request.content)
    assert body["model"] == MODEL
    assert body["max_tokens"] == 256
    assert body["system"] == "You are a support agent."
    assert body["messages"] == [{"role": "user", "content": "Where is my order?"}]


@pytest.mark.asyncio
async def test_ambient_variables_cannot_redirect_the_call(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://elsewhere.test")
    sent: list[httpx2.Request] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        sent.append(request)
        return httpx2.Response(200, json=message_json([{"type": "text", "text": "ok"}]))

    await ask(client_with(handler), "Hi", model=MODEL, system="s", max_tokens=16)

    [request] = sent
    assert request.url.host == "api.anthropic.com"
    body = json.loads(request.content)
    assert not {"temperature", "top_p", "top_k"} & body.keys()


@pytest.mark.asyncio
async def test_the_reply_has_text_stop_reason_and_usage() -> None:
    body = message_json(
        [{"type": "text", "text": "Your order has shipped."}],
        input_tokens=120,
        output_tokens=8,
    )
    reply = await ask(
        client_with(reply_with(body)), "Hi", model=MODEL, system="s", max_tokens=16
    )
    assert reply == LLMReply(
        text="Your order has shipped.",
        stop_reason="end_turn",
        input_tokens=120,
        output_tokens=8,
    )


@pytest.mark.asyncio
async def test_only_text_blocks_make_up_the_text() -> None:
    body = message_json(
        [
            {"type": "thinking", "thinking": "", "signature": "sig"},
            {"type": "text", "text": "Part one. "},
            {"type": "text", "text": "Part two."},
        ]
    )
    reply = await ask(
        client_with(reply_with(body)), "Hi", model=MODEL, system="s", max_tokens=16
    )
    assert reply.text == "Part one. Part two."


@pytest.mark.asyncio
async def test_a_cut_off_answer_says_so() -> None:
    body = message_json(
        [{"type": "text", "text": "Your order"}], stop_reason="max_tokens"
    )
    reply = await ask(
        client_with(reply_with(body)), "Hi", model=MODEL, system="s", max_tokens=16
    )
    assert reply.stop_reason == "max_tokens"


@pytest.mark.asyncio
async def test_an_api_error_comes_through_as_the_sdk_exception() -> None:
    def handler(request: httpx2.Request) -> httpx2.Response:
        error = {"type": "authentication_error", "message": "invalid x-api-key"}
        return httpx2.Response(401, json={"type": "error", "error": error})

    with pytest.raises(anthropic.AuthenticationError):
        await ask(client_with(handler), "Hi", model=MODEL, system="s", max_tokens=16)


def test_timeout_and_retries_are_set_explicitly() -> None:
    client = make_claude_client(KEY, timeout_seconds=7.5, max_retries=1)
    assert client.timeout == 7.5
    assert client.max_retries == 1


class Verdict(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label: Literal["ok", "not_ok"]
    note: str = Field(max_length=20)


VERDICT_JSON = '{"label": "ok", "note": "fine"}'


@pytest.mark.asyncio
async def test_the_request_asks_for_json_matching_the_schema() -> None:
    sent: list[httpx2.Request] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        sent.append(request)
        text_block = {"type": "text", "text": VERDICT_JSON}
        return httpx2.Response(200, json=message_json([text_block]))

    await ask_structured(
        client_with(handler),
        "Is it ok?",
        schema=Verdict,
        model=MODEL,
        system="s",
        max_tokens=64,
    )

    [request] = sent
    body = json.loads(request.content)
    assert body["output_config"] == {
        "format": {
            "type": "json_schema",
            "schema": anthropic.transform_schema(Verdict),
        }
    }
    assert body["messages"] == [{"role": "user", "content": "Is it ok?"}]


@pytest.mark.asyncio
async def test_a_valid_answer_comes_back_as_the_schema_type() -> None:
    body = message_json([{"type": "text", "text": VERDICT_JSON}])
    verdict = await ask_structured(
        client_with(reply_with(body)),
        "Is it ok?",
        schema=Verdict,
        model=MODEL,
        system="s",
        max_tokens=64,
    )
    assert verdict == Verdict(label="ok", note="fine")


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("stop_reason", "content"),
    [
        ("max_tokens", [{"type": "text", "text": '{"label": "o'}]),
        ("refusal", []),
    ],
    ids=["cut-off", "refusal"],
)
async def test_an_unfinished_answer_is_not_parsed(
    stop_reason: str, content: list[dict[str, Any]]
) -> None:
    body = message_json(content, stop_reason=stop_reason)
    with pytest.raises(StructuredOutputError) as exc_info:
        await ask_structured(
            client_with(reply_with(body)),
            "Is it ok?",
            schema=Verdict,
            model=MODEL,
            system="s",
            max_tokens=64,
        )
    assert exc_info.value.stop_reason == stop_reason
    assert exc_info.value.__cause__ is None


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "text",
    [
        '{"label": "ok", "note": "far longer than twenty characters"}',
        '{"label": "maybe", "note": "fine"}',
        "Sure! Here is the JSON you asked for.",
    ],
    ids=["too-long", "not-in-enum", "not-json"],
)
async def test_a_finished_answer_that_breaks_the_schema_is_an_error(
    text: str,
) -> None:
    body = message_json([{"type": "text", "text": text}])
    with pytest.raises(StructuredOutputError) as exc_info:
        await ask_structured(
            client_with(reply_with(body)),
            "Is it ok?",
            schema=Verdict,
            model=MODEL,
            system="s",
            max_tokens=64,
        )
    error = exc_info.value
    assert error.stop_reason == "end_turn"
    assert error.raw_text == text
    assert isinstance(error.__cause__, ValidationError)


def api_error(status: int, error_type: str, **details: str) -> Handler:
    """A handler that answers with an API error body, as the API documents it."""
    error: dict[str, Any] = {"type": error_type, "message": "test error"}
    if details:
        error["details"] = details

    def handler(request: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(status, json={"type": "error", "error": error})

    return handler


def connection_refused(request: httpx2.Request) -> httpx2.Response:
    raise httpx2.ConnectError("connection refused", request=request)


def read_timed_out(request: httpx2.Request) -> httpx2.Response:
    raise httpx2.ReadTimeout("read timed out", request=request)


async def error_from(handler: Handler) -> Exception:
    """The exception the real SDK raises for ``handler``'s answer, with no retries."""
    try:
        await ask(client_with(handler), "Hi", model=MODEL, system="s", max_tokens=16)
    except Exception as error:
        return error
    raise AssertionError("the call did not fail")


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("handler", "expected"),
    [
        (api_error(429, "rate_limit_error"), LLMFailure.TRANSIENT),
        (api_error(529, "overloaded_error"), LLMFailure.TRANSIENT),
        (api_error(500, "api_error"), LLMFailure.TRANSIENT),
        (api_error(504, "timeout_error"), LLMFailure.TRANSIENT),
        (connection_refused, LLMFailure.TRANSIENT),
        (read_timed_out, LLMFailure.TRANSIENT),
        (api_error(400, "invalid_request_error"), LLMFailure.BAD_REQUEST),
        (api_error(404, "not_found_error"), LLMFailure.BAD_REQUEST),
        (api_error(413, "request_too_large"), LLMFailure.BAD_REQUEST),
        (api_error(401, "authentication_error"), LLMFailure.NOT_ALLOWED),
        (api_error(402, "billing_error"), LLMFailure.NOT_ALLOWED),
        (api_error(403, "permission_error"), LLMFailure.NOT_ALLOWED),
        (
            api_error(
                429, "rate_limit_error", error_code="enforced_spend_limit_reached"
            ),
            LLMFailure.NOT_ALLOWED,
        ),
    ],
    ids=[
        "429",
        "529",
        "500",
        "504",
        "connection",
        "timeout",
        "400",
        "404",
        "413",
        "401",
        "402",
        "403",
        "429-spend-cap",
    ],
)
async def test_api_errors_fall_into_one_failure_kind(
    handler: Handler, expected: LLMFailure
) -> None:
    assert classify(await error_from(handler)) is expected


@pytest.mark.parametrize(
    ("stop_reason", "expected"),
    [
        ("end_turn", LLMFailure.BAD_OUTPUT),
        ("max_tokens", LLMFailure.INCOMPLETE),
        ("refusal", LLMFailure.REFUSED),
    ],
)
def test_structured_output_errors_fall_into_one_failure_kind(
    stop_reason: str, expected: LLMFailure
) -> None:
    error = StructuredOutputError("test", stop_reason=stop_reason, raw_text="")
    assert classify(error) is expected


def test_other_errors_are_not_llm_failures() -> None:
    assert classify(ValueError("not from the LLM")) is None


@pytest.mark.asyncio
async def test_a_transient_failure_waits_with_jitter_within_the_ceiling() -> None:
    error = await error_from(api_error(529, "overloaded_error"))
    for attempt, ceiling in [(0, 0.5), (1, 1.0), (2, 2.0), (6, 8.0)]:
        delay = retry_delay(error, attempt)
        assert delay is not None
        assert 0.0 <= delay <= ceiling


@pytest.mark.asyncio
async def test_retry_after_from_the_server_wins() -> None:
    def handler(request: httpx2.Request) -> httpx2.Response:
        error = {"type": "rate_limit_error", "message": "slow down"}
        return httpx2.Response(
            429, headers={"retry-after": "3"}, json={"type": "error", "error": error}
        )

    assert retry_delay(await error_from(handler), 0) == 3.0


@pytest.mark.asyncio
async def test_a_retry_after_too_long_to_wait_for_is_not_retried() -> None:
    def handler(request: httpx2.Request) -> httpx2.Response:
        error = {"type": "rate_limit_error", "message": "slow down"}
        return httpx2.Response(
            429, headers={"retry-after": "120"}, json={"type": "error", "error": error}
        )

    assert retry_delay(await error_from(handler), 0) is None


def test_bad_output_is_retried_at_once() -> None:
    error = StructuredOutputError("test", stop_reason="end_turn", raw_text="{")
    assert retry_delay(error, 0) == 0.0


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "handler",
    [
        api_error(400, "invalid_request_error"),
        api_error(401, "authentication_error"),
        api_error(429, "rate_limit_error", error_code="enforced_spend_limit_reached"),
    ],
    ids=["400", "401", "429-spend-cap"],
)
async def test_errors_that_a_retry_cannot_fix_are_not_retried(
    handler: Handler,
) -> None:
    assert retry_delay(await error_from(handler), 0) is None


@pytest.mark.parametrize("stop_reason", ["max_tokens", "refusal"])
def test_unfinished_answers_are_not_retried(stop_reason: str) -> None:
    error = StructuredOutputError("test", stop_reason=stop_reason, raw_text="")
    assert retry_delay(error, 0) is None
