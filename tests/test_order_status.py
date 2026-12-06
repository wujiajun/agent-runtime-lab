import pytest

from agent_runtime_lab.domain import OrderStatus, can_request_refund, describe_status


def test_a_str_enum_member_is_its_string_value() -> None:
    assert OrderStatus.IN_TRANSIT == "in_transit"
    assert f"{OrderStatus.PAID}" == "paid"


def test_status_is_parsed_from_its_stored_value() -> None:
    assert OrderStatus("shipped") is OrderStatus.SHIPPED


def test_unknown_status_value_is_rejected() -> None:
    with pytest.raises(ValueError):
        OrderStatus("lost")


def test_members_are_listed_in_lifecycle_order() -> None:
    assert list(OrderStatus) == [
        OrderStatus.PAID,
        OrderStatus.SHIPPED,
        OrderStatus.IN_TRANSIT,
        OrderStatus.DELIVERED,
        OrderStatus.CANCELLED,
    ]


def test_every_status_has_a_customer_description() -> None:
    assert describe_status(OrderStatus.PAID) == "Paid; preparing your order."
    assert describe_status(OrderStatus.SHIPPED) == "Handed to the carrier."
    assert describe_status(OrderStatus.IN_TRANSIT) == "On the way to you."
    assert describe_status(OrderStatus.DELIVERED) == "Delivered."
    assert describe_status(OrderStatus.CANCELLED) == "Cancelled; no charge applies."


def test_refund_allowed_when_paid_or_delivered() -> None:
    assert can_request_refund(OrderStatus.PAID)
    assert can_request_refund(OrderStatus.DELIVERED)


def test_refund_not_allowed_on_the_way_or_cancelled() -> None:
    assert not can_request_refund(OrderStatus.SHIPPED)
    assert not can_request_refund(OrderStatus.IN_TRANSIT)
    assert not can_request_refund(OrderStatus.CANCELLED)
