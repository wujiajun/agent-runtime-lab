"""The order service over HTTP: a client factory and an ``AsyncOrderLookup``."""

from http import HTTPStatus
from typing import Final

import httpx

from agent_runtime_lab.domain import OrderNotFoundError, OrderStatus, parse_status

USER_AGENT: Final = "agent-runtime-lab"


def make_order_service_client(
    base_url: str,
    *,
    timeout_seconds: float,
    transport: httpx.AsyncBaseTransport | None = None,
) -> httpx.AsyncClient:
    """Build the long-lived client. The caller owns it and must close it."""
    return httpx.AsyncClient(
        base_url=base_url,
        timeout=httpx.Timeout(timeout_seconds),
        headers={"Accept": "application/json", "User-Agent": USER_AGENT},
        transport=transport,
    )


class HttpOrderLookup:
    """An ``AsyncOrderLookup`` that asks the order service over HTTP."""

    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client

    async def get_status(self, order_id: str) -> OrderStatus:
        """GET ``/orders/{order_id}``; 404 means the order does not exist."""
        response = await self._client.get(url=f"/orders/{order_id}")
        if response.status_code == HTTPStatus.NOT_FOUND:
            raise OrderNotFoundError(order_id)

        response.raise_for_status()

        return parse_status(response.json()["status"])
