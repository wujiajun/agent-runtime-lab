import pytest

from agent_runtime_lab.domain import (
    DomainError,
    InvalidOrderStatusError,
    OrderNotFoundError,
    OrderStatus,
    RefundNotAllowedError,
    ensure_refund_allowed,
    find_status,
    parse_status,
)


def test_every_domain_error_shares_one_base() -> None:
    assert issubclass(OrderNotFoundError, DomainError)
    assert issubclass(InvalidOrderStatusError, DomainError)
    assert issubclass(RefundNotAllowedError, DomainError)


def test_domain_errors_are_not_caught_as_value_errors() -> None:
    assert not issubclass(DomainError, ValueError)


def test_parse_status_returns_the_member() -> None:
    assert parse_status("shipped") is OrderStatus.SHIPPED


def test_unknown_status_keeps_the_value_error_as_its_cause() -> None:
    with pytest.raises(InvalidOrderStatusError, match="'lost'") as exc_info:
        parse_status("lost")
    assert exc_info.value.raw == "lost"
    assert isinstance(exc_info.value.__cause__, ValueError)


def test_find_status_returns_the_stored_status(
    statuses: dict[str, OrderStatus],
) -> None:
    assert find_status("ORD-1001", statuses) is OrderStatus.PAID


def test_missing_order_hides_the_key_error(
    statuses: dict[str, OrderStatus],
) -> None:
    with pytest.raises(OrderNotFoundError, match="ORD-9999") as exc_info:
        find_status("ORD-9999", statuses)
    assert exc_info.value.order_id == "ORD-9999"
    assert exc_info.value.__cause__ is None
    assert exc_info.value.__suppress_context__


def test_refund_check_returns_quietly_when_allowed() -> None:
    ensure_refund_allowed("ORD-1001", OrderStatus.PAID)


def test_refund_on_the_way_is_refused_with_details() -> None:
    with pytest.raises(RefundNotAllowedError, match="in_transit") as exc_info:
        ensure_refund_allowed("ORD-1002", OrderStatus.IN_TRANSIT)
    assert exc_info.value.order_id == "ORD-1002"
    assert exc_info.value.status is OrderStatus.IN_TRANSIT


def test_one_except_clause_catches_every_domain_error(
    statuses: dict[str, OrderStatus],
) -> None:
    with pytest.raises(DomainError):
        find_status("ORD-9999", statuses)
