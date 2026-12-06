"""Turn a customer's raw order id into a line of output."""

from agent_runtime_lab.domain import normalize_order_id


def describe_order(raw: str) -> str:
    return f"Order {normalize_order_id(raw)}"
