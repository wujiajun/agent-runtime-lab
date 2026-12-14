from dataclasses import FrozenInstanceError
from datetime import date, timedelta

import pytest

from agent_runtime_lab.domain import (
    Money,
    Order,
    OrderStatus,
    ReturnPolicy,
    ReturnVerdict,
)

POLICY = ReturnPolicy()
DELIVERED_ON = date(2026, 11, 2)


def order(
    status: OrderStatus = OrderStatus.DELIVERED,
    delivered_on: date | None = DELIVERED_ON,
) -> Order:
    """An order of 49.99 CAD placed a week before ``DELIVERED_ON``."""
    return Order(
        order_id="ORD-1001",
        status=status,
        total=Money.of("49.99", "CAD"),
        placed_on=date(2026, 10, 26),
        delivered_on=delivered_on,
    )


def test_an_order_is_a_snapshot_that_cannot_be_changed() -> None:
    with pytest.raises(FrozenInstanceError):
        order().status = OrderStatus.CANCELLED  # pyright: ignore[reportAttributeAccessIssue]


def test_the_last_day_is_30_days_after_delivery() -> None:
    assert POLICY.last_day(DELIVERED_ON) == date(2026, 12, 2)


def test_the_window_can_be_shorter() -> None:
    policy = ReturnPolicy(window_days=14)
    assert policy.last_day(DELIVERED_ON) == date(2026, 11, 16)


@pytest.mark.parametrize(
    "status",
    [
        OrderStatus.PAID,
        OrderStatus.SHIPPED,
        OrderStatus.IN_TRANSIT,
        OrderStatus.CANCELLED,
    ],
)
def test_an_order_not_delivered_cannot_be_returned(status: OrderStatus) -> None:
    verdict = POLICY.check(order(status, delivered_on=None), today=DELIVERED_ON)
    assert verdict is ReturnVerdict.NOT_DELIVERED


def test_a_delivered_order_without_a_delivery_date_cannot_be_returned() -> None:
    verdict = POLICY.check(order(delivered_on=None), today=DELIVERED_ON)
    assert verdict is ReturnVerdict.NOT_DELIVERED


@pytest.mark.parametrize(
    ("days_after_delivery", "expected"),
    [
        (0, ReturnVerdict.ALLOWED),
        (30, ReturnVerdict.ALLOWED),
        (31, ReturnVerdict.WINDOW_CLOSED),
    ],
)
def test_the_return_window_includes_its_last_day(
    days_after_delivery: int, expected: ReturnVerdict
) -> None:
    # check(...) on delivery day + N days gives the expected verdict.
    assert (
        POLICY.check(
            order(status=OrderStatus.DELIVERED),
            DELIVERED_ON + timedelta(days=days_after_delivery),
        )
        is expected
    )


@pytest.mark.parametrize(
    "status",
    [
        OrderStatus.PAID,
        OrderStatus.SHIPPED,
        OrderStatus.IN_TRANSIT,
        OrderStatus.CANCELLED,
    ],
)
def test_a_delivery_date_alone_does_not_allow_a_return(status: OrderStatus) -> None:
    # Any status but DELIVERED, with a delivery date set: check(...) is NOT_DELIVERED.
    verdict = POLICY.check(order(status), today=DELIVERED_ON)
    assert verdict is ReturnVerdict.NOT_DELIVERED
