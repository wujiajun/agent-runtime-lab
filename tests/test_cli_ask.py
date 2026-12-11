import json

import httpx2
import pytest
from pydantic import SecretStr

from agent_runtime_lab.application.answers import Intent, SupportAnswer
from agent_runtime_lab.cli.ask import main, run
from agent_runtime_lab.config import Settings

SETTINGS = Settings(
    order_service_url="http://orders.test",
    llm_api_key=SecretStr("test-key"),
    llm_model="claude-test-model",
)
ANSWER = SupportAnswer(
    intent=Intent.ORDER_STATUS,
    order_id="ORD-1001",
    reply="Your order is on its way.",
    needs_human=False,
)


def message(text: str, stop_reason: str = "end_turn") -> dict[str, object]:
    """A Messages API response whose only content is one text block."""
    return {
        "id": "msg_test",
        "type": "message",
        "role": "assistant",
        "model": "claude-test-model",
        "content": [{"type": "text", "text": text}],
        "stop_reason": stop_reason,
        "stop_sequence": None,
        "usage": {"input_tokens": 10, "output_tokens": 20},
    }


def answer(text: str = ANSWER.model_dump_json()) -> httpx2.Response:
    """The model answers with ``text``: by default a valid SupportAnswer."""
    return httpx2.Response(200, json=message(text))


def error(status: int, error_type: str) -> httpx2.Response:
    """The API answers with an error, in the documented shape."""
    body = {"type": "error", "error": {"type": error_type, "message": "test"}}
    return httpx2.Response(status, json=body)


class FakeLLM:
    """Answers each request with the next response in the script, and records it."""

    def __init__(self, *responses: httpx2.Response) -> None:
        self.responses = list(responses)
        self.requests: list[httpx2.Request] = []

    def __call__(self, request: httpx2.Request) -> httpx2.Response:
        self.requests.append(request)
        return self.responses.pop(0)

    def client(self) -> httpx2.AsyncClient:
        return httpx2.AsyncClient(transport=httpx2.MockTransport(self))


async def no_sleep(delay: float) -> None:
    """Stands in for asyncio.sleep: retries happen without waiting."""


@pytest.mark.asyncio
async def test_an_answer_is_printed_as_validated_json(
    capsys: pytest.CaptureFixture[str],
) -> None:
    llm = FakeLLM(answer())

    code = await run("Where is ORD-1001?", SETTINGS, http_client=llm.client())

    out, err = capsys.readouterr()
    assert code == 0
    assert SupportAnswer.model_validate_json(out) == ANSWER
    assert err == ""
    [request] = llm.requests
    body = json.loads(request.content)
    assert body["messages"] == [{"role": "user", "content": "Where is ORD-1001?"}]


@pytest.mark.asyncio
async def test_a_transient_failure_is_retried(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # 529 then a valid answer: exit 0, two requests, stdout is valid JSON.
    llm = FakeLLM(error(status=529, error_type="overloaded_error"), answer())

    code = await run(
        "Where is ORD-1001?", SETTINGS, http_client=llm.client(), sleep=no_sleep
    )

    out, err = capsys.readouterr()
    assert code == 0
    assert SupportAnswer.model_validate_json(out) == ANSWER
    assert err == ""
    assert len(llm.requests) == 2
    for request in llm.requests:
        body = json.loads(request.content)
        assert body["messages"] == [{"role": "user", "content": "Where is ORD-1001?"}]


@pytest.mark.asyncio
async def test_an_invalid_answer_is_asked_for_again(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # An answer that breaks the schema, then a valid one: exit 0, two requests.
    llm = FakeLLM(httpx2.Response(200, json=message("")), answer())

    code = await run(
        "Where is ORD-1001?", SETTINGS, http_client=llm.client(), sleep=no_sleep
    )

    out, err = capsys.readouterr()
    assert code == 0
    assert SupportAnswer.model_validate_json(out) == ANSWER
    assert err == ""
    assert len(llm.requests) == 2
    for request in llm.requests:
        body = json.loads(request.content)
        assert body["messages"] == [{"role": "user", "content": "Where is ORD-1001?"}]


@pytest.mark.asyncio
async def test_a_failure_prints_nothing_on_stdout_and_exits_with_1(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # 401: exit 1, stdout empty, stderr starts with "no answer (not_allowed):",
    # one request (no retry).
    llm = FakeLLM(error(status=401, error_type="authentication_error"))

    code = await run("Where is ORD-1001?", SETTINGS, http_client=llm.client())

    out, err = capsys.readouterr()
    assert code == 1
    assert out == ""
    assert err.startswith("no answer (not_allowed):")
    assert len(llm.requests) == 1
    [request] = llm.requests
    body = json.loads(request.content)
    assert body["messages"] == [{"role": "user", "content": "Where is ORD-1001?"}]


@pytest.mark.asyncio
async def test_gives_up_after_three_attempts(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Three 529s: exit 1, three requests, stderr contains "no answer (transient):".

    llm = FakeLLM(
        error(status=529, error_type="overloaded_error"),
        error(status=529, error_type="overloaded_error"),
        error(status=529, error_type="overloaded_error"),
    )

    code = await run(
        "Where is ORD-1001?", SETTINGS, http_client=llm.client(), sleep=no_sleep
    )

    out, err = capsys.readouterr()
    assert code == 1
    assert out == ""
    assert err.startswith("no answer (transient):")
    assert len(llm.requests) == 3
    for request in llm.requests:
        body = json.loads(request.content)
        assert body["messages"] == [{"role": "user", "content": "Where is ORD-1001?"}]


@pytest.mark.asyncio
async def test_a_bug_of_our_own_is_not_turned_into_exit_1(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # If the call raises an error that is not an LLM failure, run() re-raises it.
    def raise_value_error(*args: object, **kwargs: object) -> None:
        raise ValueError("simulate a value error")

    monkeypatch.setattr(
        "agent_runtime_lab.cli.ask.call_with_retries", raise_value_error
    )

    llm = FakeLLM(answer())

    with pytest.raises(ValueError, match="simulate a value error"):
        await run("Where is ORD-1001?", SETTINGS, http_client=llm.client())

    assert llm.requests == []


@pytest.mark.parametrize("argv", [[], [""], ["   "]])
def test_no_question_prints_usage_and_exits_with_2(
    argv: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    # main(argv): exit 2, stdout empty, stderr starts with "usage:".
    assert main(argv) == 2
    out, err = capsys.readouterr()
    assert out == ""
    assert err.startswith("usage:")
