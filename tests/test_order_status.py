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


DESCRIPTIONS = [
    (OrderStatus.PAID, "Paid; preparing your order."),
    (OrderStatus.SHIPPED, "Handed to the carrier."),
    (OrderStatus.IN_TRANSIT, "On the way to you."),
    (OrderStatus.DELIVERED, "Delivered."),
    (OrderStatus.CANCELLED, "Cancelled; no charge applies."),
]

REFUND_RULES = [
    (OrderStatus.PAID, True),
    (OrderStatus.SHIPPED, False),
    (OrderStatus.IN_TRANSIT, False),
    (OrderStatus.DELIVERED, True),
    (OrderStatus.CANCELLED, False),
]


@pytest.mark.parametrize(("status", "description"), DESCRIPTIONS)
def test_customer_description(status: OrderStatus, description: str) -> None:
    assert describe_status(status) == description


@pytest.mark.parametrize(("status", "allowed"), REFUND_RULES)
def test_refund_rule(status: OrderStatus, allowed: bool) -> None:
    assert can_request_refund(status) is allowed


def test_the_tables_cover_every_status() -> None:
    assert {status for status, _ in DESCRIPTIONS} == set(OrderStatus)
    assert {status for status, _ in REFUND_RULES} == set(OrderStatus)
