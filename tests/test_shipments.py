from datetime import date

from agent_runtime_lab.domain import Shipment, ShipmentStatus

ESTIMATE = date(2026, 12, 10)


def shipment(
    status: ShipmentStatus, estimated_delivery: date | None = ESTIMATE
) -> Shipment:
    """A parcel with the given status, carried by a made-up carrier."""
    return Shipment(
        tracking_number="TRK-1",
        carrier="Example Express",
        status=status,
        estimated_delivery=estimated_delivery,
    )


def test_a_parcel_past_its_estimated_date_is_late() -> None:
    parcel = shipment(ShipmentStatus.IN_TRANSIT)
    assert parcel.is_late(today=date(2026, 12, 11)) is True


def test_a_parcel_on_its_estimated_date_is_not_late_yet() -> None:
    parcel = shipment(ShipmentStatus.OUT_FOR_DELIVERY)
    assert parcel.is_late(today=ESTIMATE) is False


def test_a_delivered_parcel_is_never_late() -> None:
    parcel = shipment(ShipmentStatus.DELIVERED)
    assert parcel.is_late(today=date(2027, 1, 31)) is False


def test_without_an_estimate_a_parcel_is_not_late() -> None:
    # In transit with no estimated date: is_late(...) is False, even years later.
    parcel = shipment(ShipmentStatus.IN_TRANSIT, estimated_delivery=None)
    assert parcel.is_late(today=date(2026, 12, 11)) is False
