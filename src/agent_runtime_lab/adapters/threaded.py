"""Adapters that move blocking calls off the event loop."""

import asyncio

from agent_runtime_lab.domain import OrderLookup, OrderStatus


class ThreadedOrderLookup:
    """An ``AsyncOrderLookup`` that runs a blocking ``OrderLookup`` in a thread."""

    def __init__(self, inner: OrderLookup) -> None:
        self._inner = inner

    async def get_status(self, order_id: str) -> OrderStatus:
        """Run the blocking lookup in a worker thread and await its result."""
        return await asyncio.to_thread(self._inner.get_status, order_id)
