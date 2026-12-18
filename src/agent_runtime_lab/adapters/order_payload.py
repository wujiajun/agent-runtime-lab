"""The order service's JSON: checked field by field, then turned into an ``Order``."""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from agent_runtime_lab.domain import Money, Order, OrderStatus


class OrderPayload(BaseModel):
    """One order as the order service sends it. Unknown fields are ignored."""

    model_config = ConfigDict(frozen=True, extra="ignore")

    order_id: str = Field(pattern=r"^ORD-\d+$")
    status: OrderStatus
    amount: Decimal = Field(ge=0, decimal_places=2)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    placed_on: date
    delivered_on: date | None = None
    tracking_number: str | None = None

    def to_order(self) -> Order:
        """Build the domain order, which checks its own invariants."""
        return Order(
            order_id=self.order_id,
            status=self.status,
            total=Money(self.amount, self.currency),
            placed_on=self.placed_on,
            delivered_on=self.delivered_on,
            tracking_number=self.tracking_number,
        )
