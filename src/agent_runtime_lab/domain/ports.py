"""Ports: what the domain needs from the outside world, written as Protocols."""

from typing import Protocol

from agent_runtime_lab.domain.order_status import OrderStatus


class OrderLookup(Protocol):
    """Somewhere the current status of an order can be found."""

    def get_status(self, order_id: str) -> OrderStatus:
        """Return the status of ``order_id``.

        Raises ``OrderNotFoundError`` if there is no such order.
        """
        ...
