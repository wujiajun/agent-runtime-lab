"""Shipments: what the carrier knows about a parcel on its way."""

from dataclasses import dataclass
from datetime import date
from enum import StrEnum


class ShipmentStatus(StrEnum):
    """The carrier's view of a parcel. The values are what the carrier reports."""

    LABEL_CREATED = "label_created"
    IN_TRANSIT = "in_transit"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    EXCEPTION = "exception"


@dataclass(frozen=True)
class Shipment:
    """One parcel, identified by the carrier's tracking number."""

    tracking_number: str
    carrier: str
    status: ShipmentStatus
    estimated_delivery: date | None = None
    delivered_on: date | None = None

    def is_late(self, today: date) -> bool:
        """True if the parcel is not delivered and its estimated date has passed."""
        return (
            self.status is not ShipmentStatus.DELIVERED
            and self.delivered_on is None
            and self.estimated_delivery is not None
            and self.estimated_delivery < today
        )
