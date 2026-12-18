"""Errors raised when a business rule is violated."""

from agent_runtime_lab.domain.order_status import OrderStatus


class DomainError(Exception):
    """Base class for every business-rule violation in the domain."""


class OrderNotFoundError(DomainError):
    """No order exists with the given id."""

    order_id: str

    def __init__(self, order_id: str) -> None:
        super().__init__(f"Order not found: {order_id}")
        self.order_id = order_id


class InvalidOrderStatusError(DomainError):
    """A stored or received value is not a known ``OrderStatus``."""

    raw: str

    def __init__(self, raw: str) -> None:
        super().__init__(f"{raw!r} is not a valid order status")
        self.raw = raw


class RefundNotAllowedError(DomainError):
    """The order's current status does not allow a refund request."""

    order_id: str
    status: OrderStatus

    def __init__(self, order_id: str, status: OrderStatus) -> None:
        super().__init__(
            f"Refund not allowed for order {order_id} with status {status}"
        )
        self.order_id = order_id
        self.status = status


class InconsistentOrderError(DomainError):
    """An order whose fields contradict each other."""

    order_id: str
    problem: str

    def __init__(self, order_id: str, problem: str) -> None:
        super().__init__(f"Order {order_id} contradicts itself: {problem}")
        self.order_id = order_id
        self.problem = problem
