from collections.abc import Callable

import pytest

from agent_runtime_lab.retry import retry


def make_flaky(failures: int) -> tuple[Callable[[], str], list[int]]:
    """A function that times out ``failures`` times and then returns "ok".

    The list records the number of every attempt.
    """
    calls: list[int] = []

    def fetch() -> str:
        calls.append(len(calls) + 1)
        if len(calls) <= failures:
            raise TimeoutError(f"attempt {len(calls)} timed out")
        return "ok"

    return fetch, calls


def test_a_first_success_is_returned_at_once() -> None:
    fetch, calls = make_flaky(failures=0)
    assert retry(attempts=3, on=(TimeoutError,))(fetch)() == "ok"
    assert calls == [1]


def test_retries_until_the_call_succeeds() -> None:
    fetch, calls = make_flaky(failures=2)
    assert retry(attempts=3, on=(TimeoutError,))(fetch)() == "ok"
    assert calls == [1, 2, 3]


def test_gives_up_after_the_last_attempt_with_the_last_error() -> None:
    fetch, calls = make_flaky(failures=5)
    with pytest.raises(TimeoutError, match="attempt 3 timed out"):
        retry(attempts=3, on=(TimeoutError,))(fetch)()
    assert calls == [1, 2, 3]


def test_other_errors_are_not_retried() -> None:
    fetch, calls = make_flaky(failures=5)
    with pytest.raises(TimeoutError):
        retry(attempts=3, on=(ConnectionError,))(fetch)()
    assert calls == [1]


@pytest.mark.parametrize("attempts", [0, -1])
def test_attempts_must_be_at_least_one(attempts: int) -> None:
    with pytest.raises(ValueError, match="at least 1"):
        retry(attempts=attempts, on=(TimeoutError,))


def test_arguments_are_passed_through() -> None:
    @retry(attempts=2, on=(TimeoutError,))
    def greet(name: str, *, punctuation: str = ".") -> str:
        return f"Hello, {name}{punctuation}"

    assert greet("Ana", punctuation="!") == "Hello, Ana!"


def test_the_decorated_function_keeps_its_name_and_docstring() -> None:
    def lookup_order() -> str:
        """Look up an order."""
        return "ORD-1001"

    decorated = retry(attempts=2, on=(TimeoutError,))(lookup_order)
    assert decorated.__name__ == "lookup_order"
    assert decorated.__doc__ == "Look up an order."
    assert decorated.__wrapped__ is lookup_order  # pyright: ignore[reportFunctionMemberAccess]
