"""Look up many orders at once, with two different answers to a failure."""

import asyncio
from collections.abc import Sequence

from agent_runtime_lab.domain import AsyncOrderLookup, OrderNotFoundError, OrderStatus


async def fetch_statuses(
    order_ids: Sequence[str], orders: AsyncOrderLookup
) -> list[OrderStatus]:
    """Look every id up concurrently; results follow the order of ``order_ids``.

    All or nothing: the first failure cancels the lookups still running, and the
    failure is raised inside an ``ExceptionGroup``.
    """
    async with asyncio.TaskGroup() as group:
        tasks = [
            group.create_task(orders.get_status(order_id)) for order_id in order_ids
        ]
    return [task.result() for task in tasks]


async def fetch_statuses_settled(
    order_ids: Sequence[str], orders: AsyncOrderLookup
) -> list[OrderStatus | OrderNotFoundError]:
    """Look every id up concurrently and keep a missing order as its error.

    Every lookup runs to the end. Any other exception is a bug, not an answer,
    so it is raised.
    """
    results = await asyncio.gather(
        *(orders.get_status(order_id) for order_id in order_ids), return_exceptions=True
    )
    settled: list[OrderStatus | OrderNotFoundError] = []
    for result in results:
        if isinstance(result, BaseException) and not isinstance(
            result, OrderNotFoundError
        ):
            raise result
        settled.append(result)
    return settled
