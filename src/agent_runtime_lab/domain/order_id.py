"""Order identifiers as customers type them and as the system stores them."""


def normalize_order_id(raw: str) -> str:
    """Return the canonical form of an order id: no surrounding spaces, upper case."""
    return raw.strip().upper()
