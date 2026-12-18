import sys

import agent_runtime_lab.domain as domain
from agent_runtime_lab.cli.lookup import describe_order
from agent_runtime_lab.domain import normalize_order_id
from agent_runtime_lab.domain.order_id import normalize_order_id as from_module


def test_cross_package_import_works() -> None:
    line = describe_order("  ord-1001  ", {"ORD-1001": "paid"})
    assert line == "Order ORD-1001: paid"


def test_package_reexports_the_same_object() -> None:
    assert normalize_order_id is from_module


def test_package_declares_its_public_api() -> None:
    assert domain.__all__ == [
        "AsyncOrderLookup",
        "DomainError",
        "InconsistentOrderError",
        "InvalidOrderStatusError",
        "Money",
        "Order",
        "OrderLookup",
        "OrderNotFoundError",
        "OrderStatus",
        "RefundNotAllowedError",
        "ReturnPolicy",
        "ReturnVerdict",
        "Shipment",
        "ShipmentStatus",
        "can_request_refund",
        "check_refund",
        "describe_status",
        "ensure_refund_allowed",
        "find_order_id",
        "find_status",
        "normalize_order_id",
        "parse_status",
        "refundable_order_ids",
    ]


def test_module_is_cached_after_first_import() -> None:
    assert sys.modules["agent_runtime_lab.domain"] is domain
