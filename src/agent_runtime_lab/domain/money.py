"""Money as a value object: an exact decimal amount in one currency."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

CENT = Decimal("0.01")


@dataclass(frozen=True)
class Money:
    """An amount in one currency; immutable, equal by amount and currency."""

    amount: Decimal
    currency: str

    def __post_init__(self) -> None:
        """Reject a malformed currency or an amount with fractions of a cent."""
        if not (
            self.currency.isalpha()
            and self.currency.isupper()
            and len(self.currency) == 3
        ):
            raise ValueError(
                f"'{self.currency}' is not a valid currency "
                "with three upper case letters"
            )

        if self.amount.quantize(CENT) != self.amount:
            raise ValueError(f"Amount {self.amount} has fractions of a cent")

    @classmethod
    def of(cls, amount: str, currency: str) -> Money:
        """Build from a decimal string such as "10.50"; never from a float."""
        return cls(Decimal(amount), currency)

    def __add__(self, other: Money) -> Money:
        """Add two amounts in the same currency."""
        if self.currency != other.currency:
            raise ValueError(f"currency mismatch: {self.currency} + {other.currency}")
        return Money(self.amount + other.amount, self.currency)
