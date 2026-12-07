"""In-memory adapters, for tests and demos."""

from collections.abc import Mapping

from agent_runtime_lab.domain import OrderStatus, find_status


class InMemoryOrderLookup:
    """An ``OrderLookup`` backed by a dictionary it copies on construction."""

    def __init__(self, statuses: Mapping[str, OrderStatus]) -> None:
        self._statuses = dict(statuses)

    def get_status(self, order_id: str) -> OrderStatus:
        """Return the stored status; an unknown id raises ``OrderNotFoundError``."""
        return find_status(order_id=order_id, statuses=self._statuses)
