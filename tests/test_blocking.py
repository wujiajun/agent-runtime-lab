import asyncio
import threading
import time
from collections.abc import Mapping

import pytest

from agent_runtime_lab.adapters.threaded import ThreadedOrderLookup
from agent_runtime_lab.application.lookups import (
    LookupTimeoutError,
    fetch_status_within,
)
from agent_runtime_lab.domain import (
    AsyncOrderLookup,
    OrderLookup,
    OrderNotFoundError,
    OrderStatus,
    find_status,
)

BLOCK = 0.1
TICK = 0.01


class BlockingLookup:
    """An ``OrderLookup`` that blocks its thread, like a synchronous driver."""

    def __init__(self, statuses: Mapping[str, OrderStatus], *, delay: float) -> None:
        self._statuses = dict(statuses)
        self._delay = delay
        self.threads: list[str] = []
        self.finished: list[str] = []

    def get_status(self, order_id: str) -> OrderStatus:
        self.threads.append(threading.current_thread().name)
        time.sleep(self._delay)
        self.finished.append(order_id)
        return find_status(order_id=order_id, statuses=self._statuses)


class NaiveAsyncLookup:
    """The mistake: an ``async def`` that calls a blocking function directly."""

    def __init__(self, inner: OrderLookup) -> None:
        self._inner = inner

    async def get_status(self, order_id: str) -> OrderStatus:
        return self._inner.get_status(order_id)


async def ticks_during(orders: AsyncOrderLookup, order_id: str) -> int:
    """Count how often another task got to run while the lookup was awaited."""
    ticks: list[None] = []

    async def heartbeat() -> None:
        while True:
            await asyncio.sleep(TICK)
            ticks.append(None)

    beat = asyncio.create_task(heartbeat())
    await asyncio.sleep(0)
    try:
        await orders.get_status(order_id)
    finally:
        beat.cancel()
    return len(ticks)


def test_a_blocking_call_freezes_the_loop(statuses: dict[str, OrderStatus]) -> None:
    orders = NaiveAsyncLookup(BlockingLookup(statuses, delay=BLOCK))
    assert asyncio.run(ticks_during(orders, "ORD-1001")) == 0


def test_a_blocking_call_ignores_the_deadline(
    statuses: dict[str, OrderStatus],
) -> None:
    orders = NaiveAsyncLookup(BlockingLookup(statuses, delay=BLOCK))
    status = asyncio.run(fetch_status_within("ORD-1001", orders, seconds=TICK))
    assert status is OrderStatus.PAID


def test_a_worker_thread_keeps_the_loop_running(
    statuses: dict[str, OrderStatus],
) -> None:
    orders = ThreadedOrderLookup(BlockingLookup(statuses, delay=BLOCK))
    assert asyncio.run(ticks_during(orders, "ORD-1001")) >= 5


def test_the_call_runs_in_another_thread(statuses: dict[str, OrderStatus]) -> None:
    inner = BlockingLookup(statuses, delay=0.0)
    asyncio.run(ThreadedOrderLookup(inner).get_status("ORD-1001"))
    assert inner.threads != [threading.current_thread().name]
    assert len(inner.threads) == 1


def test_results_and_errors_come_back(statuses: dict[str, OrderStatus]) -> None:
    orders = ThreadedOrderLookup(BlockingLookup(statuses, delay=0.0))
    assert asyncio.run(orders.get_status("ORD-1002")) is OrderStatus.IN_TRANSIT
    with pytest.raises(OrderNotFoundError, match="ORD-9999"):
        asyncio.run(orders.get_status("ORD-9999"))


def test_a_deadline_works_but_the_thread_runs_on(
    statuses: dict[str, OrderStatus],
) -> None:
    inner = BlockingLookup(statuses, delay=BLOCK)
    with pytest.raises(LookupTimeoutError):
        asyncio.run(
            fetch_status_within("ORD-1001", ThreadedOrderLookup(inner), seconds=TICK)
        )
    assert inner.finished == ["ORD-1001"]
