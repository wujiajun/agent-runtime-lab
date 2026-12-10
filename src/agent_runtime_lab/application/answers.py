"""The structured answer the customer-service model must return."""

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class Intent(StrEnum):
    """What the customer wants. The values are part of the model's contract."""

    ORDER_STATUS = "order_status"
    RETURN_OR_REFUND = "return_or_refund"
    OTHER = "other"


class SupportAnswer(BaseModel):
    """One answer to one customer message, as the model must shape it."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    intent: Intent
    order_id: str | None = Field(
        description="The order id exactly as the customer wrote it; null if none."
    )
    reply: str = Field(min_length=1, max_length=600)
    needs_human: bool = Field(
        description="True when a person must act: a refund, an exception, a complaint."
    )
