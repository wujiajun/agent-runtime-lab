from dataclasses import FrozenInstanceError
from decimal import Decimal

import pytest

from agent_runtime_lab.domain import Money


def test_float_arithmetic_is_not_exact() -> None:
    assert 0.1 + 0.2 != 0.3


def test_money_built_from_strings_adds_exactly() -> None:
    total = Money.of("0.10", "CAD") + Money.of("0.20", "CAD")
    assert total == Money.of("0.30", "CAD")


def test_same_amount_and_currency_are_equal() -> None:
    assert Money.of("10.50", "CAD") == Money.of("10.50", "CAD")


def test_same_amount_in_different_currencies_is_not_equal() -> None:
    assert Money.of("10.50", "CAD") != Money.of("10.50", "USD")


def test_money_is_immutable() -> None:
    money = Money.of("10.50", "CAD")
    with pytest.raises(FrozenInstanceError):
        money.amount = Decimal("0")  # pyright: ignore[reportAttributeAccessIssue]


def test_money_can_be_a_dict_key() -> None:
    labels = {Money.of("5.00", "CAD"): "small refund"}
    assert labels[Money.of("5.00", "CAD")] == "small refund"


def test_adding_different_currencies_is_rejected() -> None:
    with pytest.raises(ValueError, match="currency"):
        _ = Money.of("1.00", "CAD") + Money.of("1.00", "USD")


def test_sub_cent_amount_is_rejected() -> None:
    with pytest.raises(ValueError, match="cent"):
        Money.of("1.005", "CAD")


def test_decimal_built_from_a_float_is_rejected() -> None:
    with pytest.raises(ValueError, match="cent"):
        Money(Decimal(0.1), "CAD")


def test_currency_must_be_three_upper_case_letters() -> None:
    with pytest.raises(ValueError, match="currency"):
        Money.of("1.00", "cad")
