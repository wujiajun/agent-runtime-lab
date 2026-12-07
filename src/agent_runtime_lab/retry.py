"""Retry a call a fixed number of times when it raises one of the given errors."""

import functools
from collections.abc import Callable


def retry[**P, R](
    *, attempts: int, on: tuple[type[Exception], ...]
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Call the decorated function up to ``attempts`` times while it raises ``on``.

    Any other exception propagates at once. After the last attempt the last
    exception propagates unchanged.
    """

    if attempts < 1:
        raise ValueError(f"Attempts should be at least 1, got {attempts}")

    def decorate(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for _ in range(attempts - 1):
                try:
                    return func(*args, **kwargs)
                except on:
                    pass
            return func(*args, **kwargs)

        return wrapper

    return decorate
