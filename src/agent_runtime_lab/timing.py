"""Measure how long a block of code takes, with a clock that tests can replace."""

import time
from collections.abc import Callable, Generator, MutableMapping
from contextlib import contextmanager
from types import TracebackType
from typing import Self

type Clock = Callable[[], float]


class Timer:
    """Time the body of a ``with`` block; ``elapsed`` is set when the block ends."""

    _start: float
    elapsed: float | None

    def __init__(self, *, clock: Clock = time.perf_counter) -> None:
        self._clock = clock
        self.elapsed = None

    def __enter__(self) -> Self:
        self._start = self._clock()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.elapsed = self._clock() - self._start


@contextmanager
def timed(
    label: str,
    durations: MutableMapping[str, float],
    *,
    clock: Clock = time.perf_counter,
) -> Generator[None]:
    """Store how long the ``with`` body took in ``durations[label]``."""
    start = clock()
    try:
        yield
    finally:
        durations[label] = clock() - start
