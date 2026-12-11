"""Retry an async call with exponential backoff and full jitter."""

import asyncio
import logging
import random
from collections.abc import Awaitable, Callable

logger = logging.getLogger(__name__)

type Uniform = Callable[[float, float], float]
type Sleep = Callable[[float], Awaitable[None]]
type RetryDelay = Callable[[Exception, int], float | None]


def full_jitter(
    attempt: int, *, base: float, cap: float, uniform: Uniform = random.uniform
) -> float:
    """A random delay between 0 and ``min(cap, base * 2**attempt)`` seconds."""
    return uniform(0.0, min(cap, base * 2**attempt))


async def call_with_retries[T](
    call: Callable[[], Awaitable[T]],
    *,
    attempts: int,
    retry_delay: RetryDelay,
    sleep: Sleep = asyncio.sleep,
) -> T:
    """Await ``call()`` up to ``attempts`` times.

    After a failure, ``retry_delay(error, attempt)`` decides: ``None`` re-raises
    the error at once, a number of seconds sleeps that long and tries again.
    After the last attempt the last error propagates unchanged.
    """
    if attempts < 1:
        raise ValueError(f"Attempts should be at least 1, got {attempts}")

    for attempt in range(attempts - 1):
        try:
            return await call()
        except Exception as error:
            delay = retry_delay(error, attempt)
            if delay is not None:
                logger.warning(
                    "attempt %d failed (%s); retrying in %.2fs",
                    attempt + 1,
                    type(error).__name__,
                    delay,
                )
                await sleep(delay)
            else:
                raise
    return await call()
