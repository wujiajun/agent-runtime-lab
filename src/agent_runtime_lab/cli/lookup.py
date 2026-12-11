"""Turn a customer's raw order id into a line of output."""

from collections.abc import Mapping
from typing import Final

from agent_runtime_lab.domain import normalize_order_id

type StatusTable = Mapping[str, str]

NOT_FOUND: Final = "not found"


def describe_order(raw: str, statuses: StatusTable) -> str:
    order_id = normalize_order_id(raw)
    status = statuses.get(order_id)
    if status is None:
        return f"Order {order_id}: {NOT_FOUND}"
    return f"Order {order_id}: {status.replace('_', ' ')}"
