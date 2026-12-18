from datetime import date

import pytest
from pydantic import ValidationError

from agent_runtime_lab.adapters.order_payload import OrderPayload
from agent_runtime_lab.domain import InconsistentOrderError, Money, Order, OrderStatus

VALID: dict[str, object] = {
    "order_id": "ORD-1001",
    "status": "delivered",
    "amount": "49.99",
    "currency": "CAD",
    "placed_on": "2026-10-26",
    "delivered_on": "2026-11-02",
    "tracking_number": "TRK-1",
}


def test_a_valid_payload_becomes_an_order() -> None:
    assert OrderPayload.model_validate(VALID).to_order() == Order(
        order_id="ORD-1001",
        status=OrderStatus.DELIVERED,
        total=Money.of("49.99", "CAD"),
        placed_on=date(2026, 10, 26),
        delivered_on=date(2026, 11, 2),
        tracking_number="TRK-1",
    )


def test_an_unknown_field_is_ignored() -> None:
    payload = OrderPayload.model_validate({**VALID, "warehouse": "YYC-2"})
    assert payload == OrderPayload.model_validate(VALID)


@pytest.mark.parametrize(
    ("field", "value", "error_type"),
    [
        ("order_id", "1001", "string_pattern_mismatch"),
        ("status", "lost", "enum"),
        ("amount", "-1", "greater_than_equal"),
        ("placed_on", "26/10/2026", "date_from_datetime_parsing"),
    ],
)
def test_a_malformed_field_is_rejected_at_the_boundary(
    field: str, value: object, error_type: str
) -> None:
    with pytest.raises(ValidationError) as exc_info:
        OrderPayload.model_validate({**VALID, field: value})
    assert [(e["loc"][0], e["type"]) for e in exc_info.value.errors()] == [
        (field, error_type)
    ]


def test_a_contradiction_passes_the_boundary_and_is_stopped_by_the_domain() -> None:
    # VALID with "delivered_on" None: model_validate(...) accepts it,
    # to_order() raises InconsistentOrderError.

    payload = OrderPayload.model_validate({**VALID, "delivered_on": None})
    with pytest.raises(InconsistentOrderError, match="no delivery date"):
        payload.to_order()
