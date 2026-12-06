"""The lifecycle states of an order, and the rules that depend on them."""

from enum import StrEnum
from typing import assert_never


class OrderStatus(StrEnum):
    """Every state an order can be in. The values are what the system stores."""

    PAID = "paid"
    SHIPPED = "shipped"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


def describe_status(status: OrderStatus) -> str:
    """Return the sentence shown to the customer for ``status``."""
    match status:
        case OrderStatus.PAID:
            return "Paid; preparing your order."
        case OrderStatus.SHIPPED:
            return "Handed to the carrier."
        case OrderStatus.IN_TRANSIT:
            return "On the way to you."
        case OrderStatus.DELIVERED:
            return "Delivered."
        case OrderStatus.CANCELLED:
            return "Cancelled; no charge applies."
        case _:
            assert_never(status)


def can_request_refund(status: OrderStatus) -> bool:
    """A refund can be requested once paid or delivered, but not while on the way."""
    match status:
        case OrderStatus.PAID | OrderStatus.DELIVERED:
            return True
        case OrderStatus.SHIPPED | OrderStatus.IN_TRANSIT | OrderStatus.CANCELLED:
            return False
        case _:
            assert_never(status)
