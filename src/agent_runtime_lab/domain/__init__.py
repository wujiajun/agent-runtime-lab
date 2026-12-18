"""Domain layer: business rules with no dependency on frameworks or I/O."""

from agent_runtime_lab.domain.errors import (
    DomainError,
    InconsistentOrderError,
    InvalidOrderStatusError,
    OrderNotFoundError,
    RefundNotAllowedError,
)
from agent_runtime_lab.domain.money import Money
from agent_runtime_lab.domain.order_id import find_order_id, normalize_order_id
from agent_runtime_lab.domain.order_status import (
    OrderStatus,
    can_request_refund,
    describe_status,
)
from agent_runtime_lab.domain.orders import (
    Order,
    check_refund,
    ensure_refund_allowed,
    find_status,
    parse_status,
    refundable_order_ids,
)
from agent_runtime_lab.domain.ports import AsyncOrderLookup, OrderLookup
from agent_runtime_lab.domain.returns import ReturnPolicy, ReturnVerdict
from agent_runtime_lab.domain.shipments import Shipment, ShipmentStatus

__all__ = [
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
