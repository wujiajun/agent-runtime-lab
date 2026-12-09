import asyncio
from collections.abc import Callable

import httpx
import pytest

from agent_runtime_lab.adapters.order_service import (
    HttpOrderLookup,
    make_order_service_client,
)
from agent_runtime_lab.application.lookups import (
    LookupTimeoutError,
    fetch_status_within,
)
from agent_runtime_lab.domain import (
    AsyncOrderLookup,
    DomainError,
    InvalidOrderStatusError,
    OrderNotFoundError,
    OrderStatus,
)

BASE_URL = "http://orders.test"

Handler = Callable[[httpx.Request], httpx.Response]


def client_with(handler: Handler) -> httpx.AsyncClient:
    """A real client whose requests go to ``handler`` instead of the network."""
    return make_order_service_client(
        BASE_URL, timeout_seconds=2.0, transport=httpx.MockTransport(handler)
    )


def reply(status_code: int, body: object = None) -> Handler:
    """A handler that answers every request the same way."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code, json=body)

    return handler


@pytest.mark.asyncio
async def test_the_client_is_configured_from_its_arguments() -> None:
    async with make_order_service_client(BASE_URL, timeout_seconds=2.0) as client:
        assert client.base_url == httpx.URL(BASE_URL)
        assert client.timeout == httpx.Timeout(2.0)
        assert client.headers["Accept"] == "application/json"


@pytest.mark.asyncio
async def test_a_status_is_read_from_the_json_body() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"order_id": "ORD-1001", "status": "paid"})

    async with client_with(handler) as client:
        orders: AsyncOrderLookup = HttpOrderLookup(client)
        assert await orders.get_status("ORD-1001") is OrderStatus.PAID
    (request,) = seen
    assert request.method == "GET"
    assert request.url == httpx.URL("http://orders.test/orders/ORD-1001")
    assert request.headers["Accept"] == "application/json"


@pytest.mark.asyncio
async def test_404_means_the_order_does_not_exist() -> None:
    async with client_with(reply(404)) as client:
        with pytest.raises(OrderNotFoundError, match="ORD-9999"):
            await HttpOrderLookup(client).get_status("ORD-9999")


@pytest.mark.asyncio
async def test_an_unknown_status_value_is_rejected() -> None:
    async with client_with(reply(200, {"status": "lost"})) as client:
        with pytest.raises(InvalidOrderStatusError, match="lost"):
            await HttpOrderLookup(client).get_status("ORD-1001")


@pytest.mark.asyncio
async def test_a_server_error_is_not_a_domain_error() -> None:
    async with client_with(reply(503)) as client:
        with pytest.raises(httpx.HTTPStatusError) as exc_info:
            await HttpOrderLookup(client).get_status("ORD-1001")
    assert not isinstance(exc_info.value, DomainError)
    assert exc_info.value.response.status_code == 503


@pytest.mark.asyncio
async def test_a_read_timeout_is_not_order_not_found() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("no response in time", request=request)

    async with client_with(handler) as client:
        with pytest.raises(httpx.ReadTimeout):
            await HttpOrderLookup(client).get_status("ORD-1001")


@pytest.mark.asyncio
async def test_a_deadline_bounds_the_whole_call() -> None:
    async def slow(request: httpx.Request) -> httpx.Response:
        await asyncio.sleep(1.0)
        return httpx.Response(200, json={"status": "paid"})

    transport = httpx.MockTransport(slow)
    async with make_order_service_client(
        BASE_URL, timeout_seconds=2.0, transport=transport
    ) as client:
        with pytest.raises(LookupTimeoutError):
            await fetch_status_within("ORD-1001", HttpOrderLookup(client), seconds=0.02)


@pytest.mark.asyncio
async def test_the_lookup_does_not_close_the_client() -> None:
    async with client_with(reply(200, {"status": "paid"})) as client:
        orders = HttpOrderLookup(client)
        await orders.get_status("ORD-1001")
        await orders.get_status("ORD-1002")
        assert not client.is_closed
    assert client.is_closed
