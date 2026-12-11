"""In-memory adapters, for tests and demos."""

import asyncio
from collections.abc import Mapping

from agent_runtime_lab.domain import OrderStatus, find_status


class InMemoryOrderLookup:
    """An ``OrderLookup`` backed by a dictionary it copies on construction."""

    def __init__(self, statuses: Mapping[str, OrderStatus]) -> None:
        self._statuses = dict(statuses)

    def get_status(self, order_id: str) -> OrderStatus:
        """Return the stored status; an unknown id raises ``OrderNotFoundError``."""
        return find_status(order_id=order_id, statuses=self._statuses)


class DelayedOrderLookup:
    """An ``AsyncOrderLookup`` that waits before answering, like a network call."""

    def __init__(
        self, statuses: Mapping[str, OrderStatus], *, delay: float = 0.0
    ) -> None:
        self._statuses = dict(statuses)
        self._delay = delay

    async def get_status(self, order_id: str) -> OrderStatus:
        """Wait ``delay`` seconds, then answer like ``InMemoryOrderLookup``."""
        await asyncio.sleep(self._delay)
        return find_status(order_id=order_id, statuses=self._statuses)
