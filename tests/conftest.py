"""Fixtures shared by every test module in this directory."""

import socket
from collections.abc import AsyncGenerator, Iterator

import pytest
import pytest_asyncio
from loop_probe import Heartbeat, heartbeat_running

from agent_runtime_lab.domain import OrderStatus

TICK = 0.01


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


@pytest_asyncio.fixture
async def heartbeat() -> AsyncGenerator[Heartbeat]:
    """A heartbeat that runs for the whole test, on the test's event loop."""
    async with heartbeat_running(TICK) as beat:
        yield beat


@pytest.fixture(autouse=True)
def no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fail any test that tries to open a real network connection."""

    def refuse(*args: object, **kwargs: object) -> None:
        raise RuntimeError("tests must not use the network")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)
