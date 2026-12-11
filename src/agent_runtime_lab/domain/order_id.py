"""Order identifiers as customers type them and as the system stores them."""

import re
from typing import Final

ORDER_ID_PATTERN: Final = re.compile(r"ORD-\d+", flags=re.IGNORECASE)


def normalize_order_id(raw: str) -> str:
    """Return the canonical form of an order id: no surrounding spaces, upper case."""
    return raw.strip().upper()


def find_order_id(message: str) -> str | None:
    """Return the first order id mentioned in ``message``, normalized, or None."""
    match = ORDER_ID_PATTERN.search(message)
    if match is None:
        return None
    return normalize_order_id(match.group())
