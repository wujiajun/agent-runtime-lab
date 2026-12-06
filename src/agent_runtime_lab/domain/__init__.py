"""Domain layer: business rules with no dependency on frameworks or I/O."""

from agent_runtime_lab.domain.order_id import normalize_order_id

__all__ = ["normalize_order_id"]
