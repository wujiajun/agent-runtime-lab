import pytest

from agent_runtime_lab.cli.lookup import describe_order
from agent_runtime_lab.domain import normalize_order_id

STATUSES = {"ORD-1001": "in_transit"}


def test_known_order_shows_readable_status() -> None:
    assert describe_order(" ord-1001 ", STATUSES) == "Order ORD-1001: in transit"


def test_unknown_order_is_reported_not_raised() -> None:
    assert describe_order(" ord-9999 ", STATUSES) == "Order ORD-9999: not found"


def test_type_hints_are_not_enforced_at_runtime() -> None:
    with pytest.raises(AttributeError):
        normalize_order_id(1001)  # pyright: ignore[reportArgumentType]
