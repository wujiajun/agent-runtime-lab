"""The refund use case: validate a request, look the order up, decide."""

import logging
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from agent_runtime_lab.domain import (
    Money,
    OrderLookup,
    OrderStatus,
    can_request_refund,
    normalize_order_id,
)

logger = logging.getLogger(__name__)


class RefundRequest(BaseModel):
    """A refund request as it arrives from outside, validated before it is used."""

    model_config = ConfigDict(frozen=True, extra="forbid", str_strip_whitespace=True)

    order_id: str = Field(pattern=r"^ORD-\d+$")
    amount: Decimal = Field(gt=0, decimal_places=2)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    reason: str = Field(min_length=1, max_length=500)

    @field_validator("order_id", mode="before")
    @classmethod
    def canonical_order_id(cls, value: object) -> object:
        """Normalize a string order id before the pattern is checked."""
        if isinstance(value, str):
            return normalize_order_id(value)
        return value

    def to_money(self) -> Money:
        """The requested amount as a domain ``Money`` value."""
        return Money(amount=self.amount, currency=self.currency)


class RefundDecision(BaseModel):
    """Whether a refund may be requested for an order; sent back as JSON."""

    model_config = ConfigDict(frozen=True)

    order_id: str
    status: OrderStatus
    refund_allowed: bool


def decide_refund(request: RefundRequest, orders: OrderLookup) -> RefundDecision:
    """Look the order up and report whether a refund may be requested.

    An unknown order raises ``OrderNotFoundError``.
    """
    status = orders.get_status(order_id=request.order_id)
    refund_allowed = can_request_refund(status=status)

    logger.info(
        "Refund decided: order_id=%s status=%s allowed=%s",
        request.order_id,
        status,
        refund_allowed,
    )

    return RefundDecision(
        order_id=request.order_id, status=status, refund_allowed=refund_allowed
    )
