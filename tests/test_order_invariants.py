from dataclasses import replace
from datetime import date, timedelta

import pytest

from agent_runtime_lab.domain import (
    DomainError,
    InconsistentOrderError,
    Money,
    Order,
    OrderStatus,
)

PLACED_ON = date(2026, 10, 26)


def order(status: OrderStatus, delivered_on: date | None) -> Order:
    """An order placed on ``PLACED_ON`` with the given status and delivery date."""
    return Order(
        order_id="ORD-1001",
        status=status,
        total=Money.of("49.99", "CAD"),
        placed_on=PLACED_ON,
        delivered_on=delivered_on,
    )


def test_a_delivered_order_needs_a_delivery_date() -> None:
    with pytest.raises(InconsistentOrderError, match="no delivery date") as exc_info:
        order(OrderStatus.DELIVERED, delivered_on=None)
    assert exc_info.value.order_id == "ORD-1001"


def test_an_inconsistent_order_is_a_domain_error() -> None:
    assert issubclass(InconsistentOrderError, DomainError)


def test_a_changed_copy_is_checked_again() -> None:
    paid = order(OrderStatus.PAID, delivered_on=None)
    with pytest.raises(InconsistentOrderError, match="no delivery date"):
        replace(paid, status=OrderStatus.DELIVERED)


def test_an_order_can_be_delivered_on_the_day_it_was_placed() -> None:
    assert order(OrderStatus.DELIVERED, PLACED_ON).delivered_on == PLACED_ON


@pytest.mark.parametrize(
    "status",
    [
        OrderStatus.PAID,
        OrderStatus.CANCELLED,
        OrderStatus.IN_TRANSIT,
        OrderStatus.SHIPPED,
    ],
)
def test_only_a_delivered_order_has_a_delivery_date(status: OrderStatus) -> None:
    # A delivery date with any other status: InconsistentOrderError.
    with pytest.raises(
        InconsistentOrderError, match="there is a delivery date"
    ) as exc_info:
        order(status, PLACED_ON)
    assert exc_info.value.order_id == "ORD-1001"


def test_an_order_cannot_be_delivered_before_it_was_placed() -> None:
    # DELIVERED, one day before PLACED_ON: InconsistentOrderError.
    with pytest.raises(InconsistentOrderError, match="delivered before it was placed"):
        order(OrderStatus.DELIVERED, delivered_on=PLACED_ON - timedelta(days=1))
