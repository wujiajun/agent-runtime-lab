import asyncio
from collections.abc import Mapping

import pytest

from agent_runtime_lab.application.lookups import (
    fetch_statuses,
    fetch_statuses_settled,
)
from agent_runtime_lab.domain import OrderNotFoundError, OrderStatus, find_status

SLOW = 0.05


class RecordingLookup:
    """An ``AsyncOrderLookup`` with a delay per id that records what it did."""

    def __init__(
        self, statuses: Mapping[str, OrderStatus], delays: Mapping[str, float]
    ) -> None:
        self._statuses = dict(statuses)
        self._delays = dict(delays)
        self.in_flight = 0
        self.peak = 0
        self.answered: list[str] = []

    async def get_status(self, order_id: str) -> OrderStatus:
        self.in_flight += 1
        self.peak = max(self.peak, self.in_flight)
        try:
            await asyncio.sleep(self._delays.get(order_id, 0.0))
            if order_id == "ORD-CRASH":
                raise RuntimeError("lookup service crashed")
            status = find_status(order_id=order_id, statuses=self._statuses)
        finally:
            self.in_flight -= 1
        self.answered.append(order_id)
        return status


def test_results_come_back_in_input_order(statuses: dict[str, OrderStatus]) -> None:
    orders = RecordingLookup(statuses, delays={"ORD-1001": SLOW})
    result = asyncio.run(fetch_statuses(["ORD-1001", "ORD-1002"], orders))
    assert orders.answered == ["ORD-1002", "ORD-1001"]
    assert result == [OrderStatus.PAID, OrderStatus.IN_TRANSIT]


def test_lookups_run_at_the_same_time(statuses: dict[str, OrderStatus]) -> None:
    orders = RecordingLookup(statuses, delays={"ORD-1001": SLOW, "ORD-1002": SLOW})
    asyncio.run(fetch_statuses(["ORD-1001", "ORD-1002", "ORD-1001"], orders))
    assert orders.peak == 3


def test_no_ids_means_no_lookups(statuses: dict[str, OrderStatus]) -> None:
    orders = RecordingLookup(statuses, delays={})
    assert asyncio.run(fetch_statuses([], orders)) == []
    assert asyncio.run(fetch_statuses_settled([], orders)) == []


def test_one_failure_cancels_the_rest(statuses: dict[str, OrderStatus]) -> None:
    orders = RecordingLookup(statuses, delays={"ORD-1001": SLOW, "ORD-1002": SLOW})
    with pytest.raises(ExceptionGroup) as exc_info:
        asyncio.run(fetch_statuses(["ORD-1001", "ORD-9999", "ORD-1002"], orders))
    assert exc_info.group_contains(OrderNotFoundError, match="ORD-9999")
    assert orders.answered == []
    assert orders.in_flight == 0


def test_settled_keeps_every_answer(statuses: dict[str, OrderStatus]) -> None:
    orders = RecordingLookup(statuses, delays={"ORD-1001": SLOW})
    result = asyncio.run(
        fetch_statuses_settled(["ORD-1001", "ORD-9999", "ORD-1002"], orders)
    )
    first, missing, third = result
    assert first is OrderStatus.PAID
    assert isinstance(missing, OrderNotFoundError)
    assert third is OrderStatus.IN_TRANSIT


def test_settled_does_not_hide_unexpected_errors(
    statuses: dict[str, OrderStatus],
) -> None:
    orders = RecordingLookup(statuses, delays={})
    with pytest.raises(RuntimeError, match="crashed"):
        asyncio.run(fetch_statuses_settled(["ORD-1001", "ORD-CRASH"], orders))


def test_plain_gather_leaves_the_rest_running(
    statuses: dict[str, OrderStatus],
) -> None:
    orders = RecordingLookup(statuses, delays={"ORD-1001": SLOW})

    async def scenario() -> list[str]:
        with pytest.raises(OrderNotFoundError):
            await asyncio.gather(
                orders.get_status("ORD-1001"), orders.get_status("ORD-9999")
            )
        answered_when_gather_raised = list(orders.answered)
        await asyncio.sleep(SLOW * 2)
        return answered_when_gather_raised

    answered_when_gather_raised = asyncio.run(scenario())
    assert answered_when_gather_raised == []
    assert orders.answered == ["ORD-1001"]
