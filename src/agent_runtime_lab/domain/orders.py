"""Orders, and operations that report broken business rules as domain errors."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date

from agent_runtime_lab.domain.errors import (
    InconsistentOrderError,
    InvalidOrderStatusError,
    OrderNotFoundError,
    RefundNotAllowedError,
)
from agent_runtime_lab.domain.money import Money
from agent_runtime_lab.domain.order_status import OrderStatus, can_request_refund
from agent_runtime_lab.domain.ports import OrderLookup


@dataclass(frozen=True)
class Order:
    """A customer's order as the order service knows it."""

    order_id: str
    status: OrderStatus
    total: Money
    placed_on: date
    delivered_on: date | None = None
    tracking_number: str | None = None

    def __post_init__(self) -> None:
        """Reject an order whose status and dates contradict each other."""
        if self.status is OrderStatus.DELIVERED and self.delivered_on is None:
            raise InconsistentOrderError(
                self.order_id, "status is delivered but there is no delivery date"
            )
        if self.status is not OrderStatus.DELIVERED and self.delivered_on is not None:
            raise InconsistentOrderError(
                self.order_id, f"status is {self.status} but there is a delivery date"
            )
        if self.delivered_on is not None and self.delivered_on < self.placed_on:
            raise InconsistentOrderError(
                self.order_id, "delivered before it was placed"
            )


def parse_status(raw: str) -> OrderStatus:
    """Turn a stored or received value into an ``OrderStatus``."""
    try:
        return OrderStatus(raw)
    except ValueError as exc:
        raise InvalidOrderStatusError(raw) from exc


def find_status(order_id: str, statuses: Mapping[str, OrderStatus]) -> OrderStatus:
    """Return the status of ``order_id``; a missing order is a domain error."""
    try:
        return statuses[order_id]
    except KeyError:
        raise OrderNotFoundError(order_id) from None


def ensure_refund_allowed(order_id: str, status: OrderStatus) -> None:
    """Return quietly if a refund may be requested, otherwise raise."""
    if not can_request_refund(status):
        raise RefundNotAllowedError(order_id, status)


def refundable_order_ids(orders: Iterable[tuple[str, OrderStatus]]) -> list[str]:
    """Return the ids, in input order, of the orders that may request a refund."""
    return [order_id for order_id, status in orders if can_request_refund(status)]


def check_refund(order_id: str, orders: OrderLookup) -> OrderStatus:
    """Return the order's status if a refund may be requested, otherwise raise."""
    order_status = orders.get_status(order_id=order_id)
    ensure_refund_allowed(order_id=order_id, status=order_status)
    return order_status
