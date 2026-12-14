"""The shop's return policy: whether a delivered order may still be sent back."""

from dataclasses import dataclass
from datetime import date, timedelta
from enum import StrEnum

from agent_runtime_lab.domain.order_status import OrderStatus
from agent_runtime_lab.domain.orders import Order


class ReturnVerdict(StrEnum):
    """The outcome of a return check, with the reason when it is refused."""

    ALLOWED = "allowed"
    NOT_DELIVERED = "not_delivered"
    WINDOW_CLOSED = "window_closed"


@dataclass(frozen=True)
class ReturnPolicy:
    """Returns are accepted for ``window_days`` days after delivery."""

    window_days: int = 30

    def last_day(self, delivered_on: date) -> date:
        """The last day a return is accepted: ``window_days`` after delivery."""
        return delivered_on + timedelta(days=self.window_days)

    def check(self, order: Order, today: date) -> ReturnVerdict:
        """Decide whether ``order`` may be returned on ``today``."""
        if order.status is not OrderStatus.DELIVERED or order.delivered_on is None:
            return ReturnVerdict.NOT_DELIVERED
        if today > self.last_day(order.delivered_on):
            return ReturnVerdict.WINDOW_CLOSED
        return ReturnVerdict.ALLOWED
