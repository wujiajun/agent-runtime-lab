import asyncio
import time

import pytest
from loop_probe import Heartbeat, heartbeat_running

from agent_runtime_lab.adapters.in_memory import DelayedOrderLookup
from agent_runtime_lab.domain import OrderStatus

TICK = 0.01


@pytest.mark.asyncio
async def test_an_async_test_awaits_directly(statuses: dict[str, OrderStatus]) -> None:
    orders = DelayedOrderLookup(statuses, delay=TICK)
    assert await orders.get_status("ORD-1001") is OrderStatus.PAID


@pytest.mark.asyncio
async def test_the_heartbeat_ticks_while_the_test_awaits(heartbeat: Heartbeat) -> None:
    await asyncio.sleep(TICK * 10)
    assert heartbeat.ticks >= 5


@pytest.mark.asyncio
async def test_a_blocking_call_stops_the_heartbeat(heartbeat: Heartbeat) -> None:
    time.sleep(TICK * 10)
    assert heartbeat.ticks == 0


@pytest.mark.asyncio
async def test_a_worker_thread_does_not(heartbeat: Heartbeat) -> None:
    await asyncio.to_thread(time.sleep, TICK * 10)
    assert heartbeat.ticks >= 5


@pytest.mark.asyncio
async def test_leaving_the_block_stops_the_heartbeat() -> None:
    async with heartbeat_running(TICK) as beat:
        await asyncio.sleep(TICK * 5)
    ticks_at_exit = beat.ticks
    await asyncio.sleep(TICK * 5)
    assert beat.stopped
    assert beat.ticks == ticks_at_exit


@pytest.mark.asyncio
async def test_an_error_in_the_block_still_stops_the_heartbeat() -> None:
    beat = Heartbeat()
    with pytest.raises(RuntimeError, match="body failed"):
        async with heartbeat_running(TICK) as beat:
            raise RuntimeError("body failed")
    assert beat.stopped
