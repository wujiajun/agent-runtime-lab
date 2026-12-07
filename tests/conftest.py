"""Fixtures shared by every test module in this directory."""

from collections.abc import Iterator

import pytest

from agent_runtime_lab.domain import OrderStatus


@pytest.fixture
def statuses() -> Iterator[dict[str, OrderStatus]]:
    """Orders known to the tests; after each test the data must be unchanged."""
    data: dict[str, OrderStatus] = {
        "ORD-1001": OrderStatus.PAID,
        "ORD-1002": OrderStatus.IN_TRANSIT,
    }
    snapshot = dict(data)
    yield data
    assert data == snapshot, "the code under test changed its input"
