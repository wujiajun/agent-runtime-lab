import pytest

from agent_runtime_lab.adapters.in_memory import InMemoryOrderLookup
from agent_runtime_lab.domain import (
    OrderLookup,
    OrderNotFoundError,
    OrderStatus,
    RefundNotAllowedError,
    check_refund,
)


def test_the_fake_returns_a_stored_status(statuses: dict[str, OrderStatus]) -> None:
    orders = InMemoryOrderLookup(statuses)
    assert orders.get_status("ORD-1001") is OrderStatus.PAID


def test_the_fake_reports_an_unknown_order_as_a_domain_error(
    statuses: dict[str, OrderStatus],
) -> None:
    orders = InMemoryOrderLookup(statuses)
    with pytest.raises(OrderNotFoundError, match="ORD-9999"):
        orders.get_status("ORD-9999")


def test_the_fake_keeps_its_own_copy_of_the_data() -> None:
    data = {"ORD-1001": OrderStatus.PAID}
    orders = InMemoryOrderLookup(data)
    data["ORD-1001"] = OrderStatus.CANCELLED
    assert orders.get_status("ORD-1001") is OrderStatus.PAID


def test_check_refund_returns_the_status_when_allowed(
    statuses: dict[str, OrderStatus],
) -> None:
    orders: OrderLookup = InMemoryOrderLookup(statuses)
    assert check_refund("ORD-1001", orders) is OrderStatus.PAID


def test_check_refund_refuses_an_order_on_the_way(
    statuses: dict[str, OrderStatus],
) -> None:
    orders: OrderLookup = InMemoryOrderLookup(statuses)
    with pytest.raises(RefundNotAllowedError, match="in_transit"):
        check_refund("ORD-1002", orders)


def test_check_refund_lets_order_not_found_through(
    statuses: dict[str, OrderStatus],
) -> None:
    orders: OrderLookup = InMemoryOrderLookup(statuses)
    with pytest.raises(OrderNotFoundError):
        check_refund("ORD-9999", orders)


class AlwaysDelivered:
    """Satisfies ``OrderLookup`` without naming it: structural typing."""

    def get_status(self, order_id: str) -> OrderStatus:
        return OrderStatus.DELIVERED


def test_any_class_with_the_right_method_is_an_order_lookup() -> None:
    assert check_refund("ORD-42", AlwaysDelivered()) is OrderStatus.DELIVERED
