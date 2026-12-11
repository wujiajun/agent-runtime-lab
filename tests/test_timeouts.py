import asyncio
from collections.abc import Mapping

import pytest

from agent_runtime_lab.application.lookups import (
    LookupTimeoutError,
    fetch_status_within,
)
from agent_runtime_lab.domain import OrderNotFoundError, OrderStatus, find_status

LATE = 1.0
DEADLINE = 0.02


class SlowLookup:
    """An ``AsyncOrderLookup`` that receives a request at once and answers later."""

    def __init__(
        self, statuses: Mapping[str, OrderStatus], *, reply_delay: float
    ) -> None:
        self._statuses = dict(statuses)
        self._reply_delay = reply_delay
        self.received: list[str] = []
        self.cancelled: list[str] = []

    async def get_status(self, order_id: str) -> OrderStatus:
        self.received.append(order_id)
        try:
            await asyncio.sleep(self._reply_delay)
        except asyncio.CancelledError:
            self.cancelled.append(order_id)
            raise
        return find_status(order_id=order_id, statuses=self._statuses)


def test_an_answer_within_the_deadline_is_returned(
    statuses: dict[str, OrderStatus],
) -> None:
    orders = SlowLookup(statuses, reply_delay=0.0)
    status = asyncio.run(fetch_status_within("ORD-1001", orders, seconds=DEADLINE))
    assert status is OrderStatus.PAID


def test_a_late_answer_raises_lookup_timeout(statuses: dict[str, OrderStatus]) -> None:
    orders = SlowLookup(statuses, reply_delay=LATE)
    with pytest.raises(LookupTimeoutError, match="ORD-1001") as exc_info:
        asyncio.run(fetch_status_within("ORD-1001", orders, seconds=DEADLINE))
    assert exc_info.value.order_id == "ORD-1001"
    assert exc_info.value.seconds == DEADLINE
    assert isinstance(exc_info.value.__cause__, TimeoutError)


def test_the_late_call_is_cancelled(statuses: dict[str, OrderStatus]) -> None:
    orders = SlowLookup(statuses, reply_delay=LATE)
    with pytest.raises(LookupTimeoutError):
        asyncio.run(fetch_status_within("ORD-1001", orders, seconds=DEADLINE))
    assert orders.cancelled == ["ORD-1001"]


def test_a_timeout_does_not_mean_the_request_failed(
    statuses: dict[str, OrderStatus],
) -> None:
    orders = SlowLookup(statuses, reply_delay=LATE)
    with pytest.raises(LookupTimeoutError):
        asyncio.run(fetch_status_within("ORD-1001", orders, seconds=DEADLINE))
    assert orders.received == ["ORD-1001"]


def test_a_domain_error_is_not_a_timeout(statuses: dict[str, OrderStatus]) -> None:
    orders = SlowLookup(statuses, reply_delay=0.0)
    with pytest.raises(OrderNotFoundError, match="ORD-9999"):
        asyncio.run(fetch_status_within("ORD-9999", orders, seconds=DEADLINE))


def test_cancelling_from_outside_is_not_a_timeout(
    statuses: dict[str, OrderStatus],
) -> None:
    orders = SlowLookup(statuses, reply_delay=LATE)

    async def scenario() -> None:
        task = asyncio.create_task(
            fetch_status_within("ORD-1001", orders, seconds=LATE * 2)
        )
        await asyncio.sleep(0)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

    asyncio.run(scenario())
    assert orders.cancelled == ["ORD-1001"]
