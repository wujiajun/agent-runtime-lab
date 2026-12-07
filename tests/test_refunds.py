from decimal import Decimal

import pytest
from pydantic import ValidationError

from agent_runtime_lab.adapters.in_memory import InMemoryOrderLookup
from agent_runtime_lab.application.refunds import (
    RefundDecision,
    RefundRequest,
    decide_refund,
)
from agent_runtime_lab.domain import Money, OrderNotFoundError, OrderStatus

VALID = {
    "order_id": " ord-1001 ",
    "amount": "10.50",
    "currency": "CAD",
    "reason": "Arrived damaged",
}


def test_a_valid_request_is_parsed_from_json() -> None:
    request = RefundRequest.model_validate_json(
        '{"order_id": " ord-1001 ", "amount": "10.50",'
        ' "currency": "CAD", "reason": "Arrived damaged"}'
    )
    assert request.order_id == "ORD-1001"
    assert request.amount == Decimal("10.50")


def test_a_json_number_is_converted_to_decimal() -> None:
    request = RefundRequest.model_validate({**VALID, "amount": 10.5})
    assert request.amount == Decimal("10.5")


def test_every_problem_is_reported_at_once() -> None:
    payload = {
        "order_id": "1001",
        "amount": "-1",
        "currency": "cad",
        "reason": "Arrived damaged",
        "note": "extra",
    }
    with pytest.raises(ValidationError) as exc_info:
        RefundRequest.model_validate(payload)
    locations = {error["loc"][0] for error in exc_info.value.errors()}
    assert locations == {"order_id", "amount", "currency", "note"}


@pytest.mark.parametrize(
    ("field", "value", "error_type"),
    [
        ("amount", "1.005", "decimal_max_places"),
        ("amount", "0", "greater_than"),
        ("reason", "   ", "string_too_short"),
        ("order_id", 1001, "string_type"),
    ],
)
def test_one_bad_field_is_rejected_with_its_error_type(
    field: str, value: object, error_type: str
) -> None:
    with pytest.raises(ValidationError) as exc_info:
        RefundRequest.model_validate({**VALID, field: value})
    errors = exc_info.value.errors()
    assert [(error["loc"][0], error["type"]) for error in errors] == [
        (field, error_type)
    ]


def test_a_request_is_immutable() -> None:
    request = RefundRequest.model_validate(VALID)
    with pytest.raises(ValidationError, match="frozen"):
        request.amount = Decimal("1.00")  # pyright: ignore[reportAttributeAccessIssue]


def test_the_amount_becomes_domain_money() -> None:
    request = RefundRequest.model_validate(VALID)
    assert request.to_money() == Money.of("10.50", "CAD")


def test_a_refused_decision_is_serialized_to_json(
    statuses: dict[str, OrderStatus],
) -> None:
    request = RefundRequest.model_validate({**VALID, "order_id": "ORD-1002"})
    decision = decide_refund(request, InMemoryOrderLookup(statuses))
    assert decision.model_dump_json() == (
        '{"order_id":"ORD-1002","status":"in_transit","refund_allowed":false}'
    )


def test_an_allowed_decision(statuses: dict[str, OrderStatus]) -> None:
    request = RefundRequest.model_validate(VALID)
    decision = decide_refund(request, InMemoryOrderLookup(statuses))
    assert decision == RefundDecision(
        order_id="ORD-1001", status=OrderStatus.PAID, refund_allowed=True
    )


def test_an_unknown_order_is_not_turned_into_a_decision(
    statuses: dict[str, OrderStatus],
) -> None:
    request = RefundRequest.model_validate({**VALID, "order_id": "ORD-9999"})
    with pytest.raises(OrderNotFoundError):
        decide_refund(request, InMemoryOrderLookup(statuses))
