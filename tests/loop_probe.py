"""A heartbeat task that shows whether the event loop is free to run others."""

import asyncio
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager, suppress
from dataclasses import dataclass


@dataclass
class Heartbeat:
    """What a running heartbeat has seen so far."""

    ticks: int = 0
    stopped: bool = False


@asynccontextmanager
async def heartbeat_running(interval: float) -> AsyncGenerator[Heartbeat]:
    """Tick every ``interval`` seconds in a background task until the block ends."""
    beat = Heartbeat()

    async def tick_interval() -> None:
        while True:
            await asyncio.sleep(interval)
            beat.ticks += 1

    task = asyncio.create_task(tick_interval())
    await asyncio.sleep(0)
    try:
        yield beat
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
        beat.stopped = True
