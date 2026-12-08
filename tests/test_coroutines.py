import asyncio
import inspect

import pytest

from agent_runtime_lab.adapters.in_memory import DelayedOrderLookup
from agent_runtime_lab.domain import AsyncOrderLookup, OrderNotFoundError, OrderStatus


async def step(name: str, trace: list[str], *, pause: bool) -> None:
    trace.append(f"{name} start")
    if pause:
        await asyncio.sleep(0)
    trace.append(f"{name} end")


async def run_two_tasks(*, pause: bool) -> tuple[list[str], list[str]]:
    trace: list[str] = []
    first = asyncio.create_task(step("a", trace, pause=pause))
    second = asyncio.create_task(step("b", trace, pause=pause))
    before = list(trace)
    await first
    await second
    return before, trace


def test_calling_a_coroutine_function_does_not_run_it() -> None:
    trace: list[str] = []
    coroutine = step("a", trace, pause=False)
    assert inspect.iscoroutine(coroutine)
    assert trace == []
    asyncio.run(coroutine)
    assert trace == ["a start", "a end"]


def test_await_returns_the_result(statuses: dict[str, OrderStatus]) -> None:
    orders: AsyncOrderLookup = DelayedOrderLookup(statuses, delay=0.01)
    assert asyncio.run(orders.get_status("ORD-1001")) is OrderStatus.PAID


def test_an_exception_passes_through_await(statuses: dict[str, OrderStatus]) -> None:
    orders: AsyncOrderLookup = DelayedOrderLookup(statuses)
    with pytest.raises(OrderNotFoundError, match="ORD-9999"):
        asyncio.run(orders.get_status("ORD-9999"))


def test_tasks_take_turns_at_each_await() -> None:
    before, after = asyncio.run(run_two_tasks(pause=True))
    assert before == []
    assert after == ["a start", "b start", "a end", "b end"]


def test_a_task_without_await_runs_to_the_end() -> None:
    before, after = asyncio.run(run_two_tasks(pause=False))
    assert before == []
    assert after == ["a start", "a end", "b start", "b end"]
