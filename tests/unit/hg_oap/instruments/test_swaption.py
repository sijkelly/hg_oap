"""Tests for swaption instrument type."""
from datetime import date

import pytest

from hg_oap.impl.assets.currency import Currencies
from hg_oap.instruments.index import Index
from hg_oap.instruments.instrument import Instrument
from hg_oap.instruments.swap import (
    FixedFloatSwap,
    FixedLeg,
    FloatingLeg,
    PaymentFrequency,
    Swap,
)
from hg_oap.instruments.swaption import (
    ExerciseStyle,
    OptionType,
    Swaption,
)
from hg_oap.units.default_unit_system import U
from hg_oap.units.quantity import Quantity


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

USD = Currencies.USD.value
HENRY_HUB = Index(symbol="HH_LD1")


def _mmbtu_qty(amount: float) -> Quantity:
    return Quantity(qty=amount, unit=U.MMBtu)


def _price_per_mmbtu(amount: float) -> Quantity:
    return Quantity(qty=amount, unit=USD.unit / U.MMBtu)


def _make_underlying_swap() -> FixedFloatSwap:
    fixed = FixedLeg(
        notional_quantity=_mmbtu_qty(10_000.0),
        currency=USD,
        payment_frequency=PaymentFrequency.MONTHLY,
        fixed_price=_price_per_mmbtu(3.50),
    )
    floating = FloatingLeg(
        notional_quantity=_mmbtu_qty(10_000.0),
        currency=USD,
        payment_frequency=PaymentFrequency.MONTHLY,
        index=HENRY_HUB,
    )
    return FixedFloatSwap(
        symbol="HH-CAL26-FF",
        fixed_leg=fixed,
        floating_leg=floating,
        effective_date=date(2026, 1, 1),
        termination_date=date(2026, 12, 31),
    )


# ---------------------------------------------------------------------------
# ExerciseStyle enum
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "member,value",
    [
        (ExerciseStyle.EUROPEAN, "European"),
        (ExerciseStyle.AMERICAN, "American"),
        (ExerciseStyle.BERMUDAN, "Bermudan"),
    ],
)
def test_exercise_style_values(member, value):
    assert member.value == value


# ---------------------------------------------------------------------------
# OptionType enum
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "member,value",
    [
        (OptionType.PAYER, "Payer"),
        (OptionType.RECEIVER, "Receiver"),
    ],
)
def test_option_type_values(member, value):
    assert member.value == value


# ---------------------------------------------------------------------------
# Swaption creation
# ---------------------------------------------------------------------------


def test_swaption_creation():
    underlying = _make_underlying_swap()

    swaption = Swaption(
        symbol="HH-CAL26-SWPTN",
        underlying=underlying,
        option_type=OptionType.PAYER,
        exercise_style=ExerciseStyle.EUROPEAN,
        expiry_date=date(2025, 12, 15),
    )
    assert swaption.symbol == "HH-CAL26-SWPTN"
    assert swaption.underlying is underlying
    assert swaption.option_type == OptionType.PAYER
    assert swaption.exercise_style == ExerciseStyle.EUROPEAN
    assert swaption.expiry_date == date(2025, 12, 15)


def test_swaption_inherits_instrument():
    swaption = Swaption(
        symbol="TEST",
        underlying=_make_underlying_swap(),
        option_type=OptionType.PAYER,
    )
    assert isinstance(swaption, Instrument)


def test_swaption_default_exercise_style():
    swaption = Swaption(
        symbol="TEST",
        underlying=_make_underlying_swap(),
        option_type=OptionType.RECEIVER,
    )
    assert swaption.exercise_style == ExerciseStyle.EUROPEAN


def test_swaption_default_expiry_is_swap_effective_date():
    underlying = _make_underlying_swap()
    swaption = Swaption(
        symbol="TEST",
        underlying=underlying,
        option_type=OptionType.PAYER,
    )
    assert swaption.expiry_date == underlying.effective_date


def test_swaption_with_strike_and_premium():
    strike = _price_per_mmbtu(4.00)
    premium = _price_per_mmbtu(0.25)

    swaption = Swaption(
        symbol="TEST",
        underlying=_make_underlying_swap(),
        option_type=OptionType.PAYER,
        strike_price=strike,
        premium=premium,
    )
    assert swaption.strike_price is strike
    assert swaption.premium is premium


def test_swaption_no_strike_defaults_to_none():
    swaption = Swaption(
        symbol="TEST",
        underlying=_make_underlying_swap(),
        option_type=OptionType.PAYER,
    )
    assert swaption.strike_price is None
    assert swaption.premium is None


# ---------------------------------------------------------------------------
# Payer vs Receiver
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "option_type",
    [OptionType.PAYER, OptionType.RECEIVER],
)
def test_swaption_option_types(option_type):
    swaption = Swaption(
        symbol="TEST",
        underlying=_make_underlying_swap(),
        option_type=option_type,
    )
    assert swaption.option_type == option_type


# ---------------------------------------------------------------------------
# Exercise styles
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "style",
    [ExerciseStyle.EUROPEAN, ExerciseStyle.AMERICAN, ExerciseStyle.BERMUDAN],
)
def test_swaption_exercise_styles(style):
    swaption = Swaption(
        symbol="TEST",
        underlying=_make_underlying_swap(),
        option_type=OptionType.PAYER,
        exercise_style=style,
    )
    assert swaption.exercise_style == style


# ---------------------------------------------------------------------------
# Frozen (immutability)
# ---------------------------------------------------------------------------


def test_swaption_is_frozen():
    swaption = Swaption(
        symbol="FROZEN",
        underlying=_make_underlying_swap(),
        option_type=OptionType.PAYER,
    )
    with pytest.raises(AttributeError):
        swaption.symbol = "CHANGED"
