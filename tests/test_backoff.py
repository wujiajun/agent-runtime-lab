import asyncio
import logging

import pytest

from agent_runtime_lab.backoff import call_with_retries, full_jitter


def highest(low: float, high: float) -> float:
    return high


def lowest(low: float, high: float) -> float:
    return low


def test_the_ceiling_doubles_until_the_cap() -> None:
    ceilings = [
        full_jitter(attempt, base=0.5, cap=8.0, uniform=highest) for attempt in range(7)
    ]
    assert ceilings == [0.5, 1.0, 2.0, 4.0, 8.0, 8.0, 8.0]


def test_full_jitter_can_wait_not_at_all() -> None:
    assert full_jitter(3, base=0.5, cap=8.0, uniform=lowest) == 0.0


def test_the_real_random_delay_stays_within_bounds() -> None:
    delays = [full_jitter(2, base=0.5, cap=8.0) for _ in range(200)]
    assert all(0.0 <= delay <= 2.0 for delay in delays)
    assert len(set(delays)) > 1


class Flaky:
    """An async call that raises each error in ``errors`` once, then returns "ok"."""

    def __init__(self, *errors: BaseException) -> None:
        self.errors = list(errors)
        self.calls = 0

    async def __call__(self) -> str:
        self.calls += 1
        if self.errors:
            raise self.errors.pop(0)
        return "ok"


class RecordingSleep:
    def __init__(self) -> None:
        self.delays: list[float] = []

    async def __call__(self, delay: float) -> None:
        self.delays.append(delay)


def retry_timeouts(error: Exception, attempt: int) -> float | None:
    """Retry ``TimeoutError`` after 10, 20, 30... seconds; nothing else."""
    return 10.0 * (attempt + 1) if isinstance(error, TimeoutError) else None


@pytest.mark.asyncio
async def test_a_first_success_does_not_sleep() -> None:
    call, sleep = Flaky(), RecordingSleep()
    result = await call_with_retries(
        call, attempts=3, retry_delay=retry_timeouts, sleep=sleep
    )
    assert result == "ok"
    assert call.calls == 1
    assert sleep.delays == []


@pytest.mark.asyncio
async def test_sleeps_the_policy_delay_between_attempts() -> None:
    call, sleep = Flaky(TimeoutError(), TimeoutError()), RecordingSleep()
    result = await call_with_retries(
        call, attempts=3, retry_delay=retry_timeouts, sleep=sleep
    )
    assert result == "ok"
    assert call.calls == 3
    assert sleep.delays == [10.0, 20.0]


@pytest.mark.asyncio
async def test_gives_up_after_the_last_attempt_with_the_last_error() -> None:
    last = TimeoutError("third")
    call, sleep = Flaky(TimeoutError(), TimeoutError(), last), RecordingSleep()
    with pytest.raises(TimeoutError) as exc_info:
        await call_with_retries(
            call, attempts=3, retry_delay=retry_timeouts, sleep=sleep
        )
    assert exc_info.value is last
    assert call.calls == 3
    assert sleep.delays == [10.0, 20.0]


@pytest.mark.asyncio
async def test_an_error_the_policy_refuses_is_raised_at_once() -> None:
    call, sleep = Flaky(ValueError("bad request")), RecordingSleep()
    with pytest.raises(ValueError, match="bad request"):
        await call_with_retries(
            call, attempts=3, retry_delay=retry_timeouts, sleep=sleep
        )
    assert call.calls == 1
    assert sleep.delays == []


@pytest.mark.asyncio
async def test_cancellation_is_never_retried() -> None:
    seen: list[BaseException] = []

    def retry_everything(error: Exception, attempt: int) -> float | None:
        seen.append(error)
        return 0.0

    call = Flaky(asyncio.CancelledError())
    with pytest.raises(asyncio.CancelledError):
        await call_with_retries(
            call, attempts=3, retry_delay=retry_everything, sleep=RecordingSleep()
        )
    assert seen == []


@pytest.mark.asyncio
async def test_each_retry_is_logged(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.WARNING, logger="agent_runtime_lab")
    await call_with_retries(
        Flaky(TimeoutError()),
        attempts=2,
        retry_delay=retry_timeouts,
        sleep=RecordingSleep(),
    )
    [record] = caplog.records
    assert record.getMessage() == "attempt 1 failed (TimeoutError); retrying in 10.00s"


@pytest.mark.parametrize("attempts", [0, -1])
@pytest.mark.asyncio
async def test_attempts_must_be_at_least_one(attempts: int) -> None:
    with pytest.raises(ValueError, match="at least 1"):
        await call_with_retries(
            Flaky(),
            attempts=attempts,
            retry_delay=retry_timeouts,
            sleep=RecordingSleep(),
        )
