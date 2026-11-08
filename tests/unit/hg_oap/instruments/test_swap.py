"""Tests for swap instrument types."""
from datetime import date

import pytest

from hg_oap.impl.assets.currency import Currencies
from hg_oap.instruments.index import Index
from hg_oap.instruments.instrument import Instrument
from hg_oap.instruments.swap import (
    BasisSwap,
    FixedFloatSwap,
    FixedLeg,
    FloatingLeg,
    PaymentFrequency,
    Swap,
    SwapLeg,
    SwapSettlementMethod,
    _month_diff,
)
from hg_oap.units.default_unit_system import U
from hg_oap.units.quantity import Quantity


# ---------------------------------------------------------------------------
# Fixtures — lightweight helpers (no pytest fixtures needed, plain factories)
# ---------------------------------------------------------------------------

USD = Currencies.USD.value


def _usd_qty(amount: float) -> Quantity:
    return Quantity(qty=amount, unit=USD.unit)


def _mmbtu_qty(amount: float) -> Quantity:
    return Quantity(qty=amount, unit=U.MMBtu)


def _price_per_mmbtu(amount: float) -> Quantity:
    return Quantity(qty=amount, unit=USD.unit / U.MMBtu)


HENRY_HUB = Index(symbol="HH_LD1")
ALGONQUIN = Index(symbol="AGT")


def _make_fixed_leg(price: float = 3.50, notional: float = 10_000.0) -> FixedLeg:
    return FixedLeg(
        notional_quantity=_mmbtu_qty(notional),
        currency=USD,
        payment_frequency=PaymentFrequency.MONTHLY,
        fixed_price=_price_per_mmbtu(price),
    )


def _make_floating_leg(
    index: Index = HENRY_HUB,
    notional: float = 10_000.0,
    spread: Quantity | None = None,
) -> FloatingLeg:
    return FloatingLeg(
        notional_quantity=_mmbtu_qty(notional),
        currency=USD,
        payment_frequency=PaymentFrequency.MONTHLY,
        index=index,
        spread=spread,
    )


# ---------------------------------------------------------------------------
# PaymentFrequency enum
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "member,value",
    [
        (PaymentFrequency.DAILY, "Daily"),
        (PaymentFrequency.WEEKLY, "Weekly"),
        (PaymentFrequency.MONTHLY, "Monthly"),
        (PaymentFrequency.QUARTERLY, "Quarterly"),
        (PaymentFrequency.SEMI_ANNUAL, "Semi-Annual"),
        (PaymentFrequency.ANNUAL, "Annual"),
    ],
)
def test_payment_frequency_values(member, value):
    assert member.value == value


# ---------------------------------------------------------------------------
# SwapSettlementMethod enum
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "member,value",
    [
        (SwapSettlementMethod.FINANCIAL, "Financial"),
        (SwapSettlementMethod.PHYSICAL, "Physical"),
    ],
)
def test_settlement_method_values(member, value):
    assert member.value == value


# ---------------------------------------------------------------------------
# SwapLeg
# ---------------------------------------------------------------------------


def test_swap_leg_creation():
    leg = SwapLeg(
        notional_quantity=_mmbtu_qty(10_000.0),
        currency=USD,
        payment_frequency=PaymentFrequency.MONTHLY,
    )
    assert leg.notional_quantity.qty == 10_000.0
    assert leg.currency is USD
    assert leg.payment_frequency == PaymentFrequency.MONTHLY


def test_swap_leg_default_frequency():
    leg = SwapLeg(
        notional_quantity=_mmbtu_qty(5_000.0),
        currency=USD,
    )
    assert leg.payment_frequency == PaymentFrequency.MONTHLY


# ---------------------------------------------------------------------------
# FixedLeg
# ---------------------------------------------------------------------------


def test_fixed_leg_creation():
    leg = _make_fixed_leg(price=4.25, notional=20_000.0)
    assert leg.fixed_price.qty == 4.25
    assert leg.notional_quantity.qty == 20_000.0


def test_fixed_leg_inherits_swap_leg():
    leg = _make_fixed_leg()
    assert isinstance(leg, SwapLeg)


# ---------------------------------------------------------------------------
# FloatingLeg
# ---------------------------------------------------------------------------


def test_floating_leg_creation():
    leg = _make_floating_leg()
    assert leg.index is HENRY_HUB
    assert leg.spread is None


def test_floating_leg_with_spread():
    spread = _price_per_mmbtu(0.10)
    leg = _make_floating_leg(spread=spread)
    assert leg.spread is not None
    assert leg.spread.qty == 0.10


def test_floating_leg_inherits_swap_leg():
    leg = _make_floating_leg()
    assert isinstance(leg, SwapLeg)


# ---------------------------------------------------------------------------
# FixedFloatSwap
# ---------------------------------------------------------------------------


def test_fixed_float_swap_creation():
    fixed = _make_fixed_leg(price=3.50)
    floating = _make_floating_leg()

    swap = FixedFloatSwap(
        symbol="HH-CAL26-FF",
        fixed_leg=fixed,
        floating_leg=floating,
        effective_date=date(2026, 1, 1),
        termination_date=date(2026, 12, 31),
    )
    assert swap.symbol == "HH-CAL26-FF"
    assert swap.fixed_leg is fixed
    assert swap.floating_leg is floating
    assert swap.effective_date == date(2026, 1, 1)
    assert swap.termination_date == date(2026, 12, 31)


def test_fixed_float_swap_inherits_swap():
    swap = FixedFloatSwap(
        symbol="TEST",
        fixed_leg=_make_fixed_leg(),
        floating_leg=_make_floating_leg(),
        effective_date=date(2026, 1, 1),
        termination_date=date(2026, 6, 30),
    )
    assert isinstance(swap, Swap)
    assert isinstance(swap, Instrument)


def test_fixed_float_swap_default_settlement():
    swap = FixedFloatSwap(
        symbol="TEST",
        fixed_leg=_make_fixed_leg(),
        floating_leg=_make_floating_leg(),
        effective_date=date(2026, 1, 1),
        termination_date=date(2026, 12, 31),
    )
    assert swap.settlement_method == SwapSettlementMethod.FINANCIAL


def test_fixed_float_swap_pay_receive_legs():
    fixed = _make_fixed_leg()
    floating = _make_floating_leg()

    swap = FixedFloatSwap(
        symbol="TEST",
        fixed_leg=fixed,
        floating_leg=floating,
        effective_date=date(2026, 1, 1),
        termination_date=date(2026, 12, 31),
    )
    assert swap.pay_leg is fixed
    assert swap.receive_leg is floating


# ---------------------------------------------------------------------------
# BasisSwap
# ---------------------------------------------------------------------------


def test_basis_swap_creation():
    leg_a = _make_floating_leg(index=HENRY_HUB)
    leg_b = _make_floating_leg(index=ALGONQUIN)

    swap = BasisSwap(
        symbol="HH-AGT-CAL26",
        leg_a=leg_a,
        leg_b=leg_b,
        effective_date=date(2026, 1, 1),
        termination_date=date(2026, 12, 31),
    )
    assert swap.symbol == "HH-AGT-CAL26"
    assert swap.leg_a is leg_a
    assert swap.leg_b is leg_b


def test_basis_swap_inherits_swap():
    swap = BasisSwap(
        symbol="TEST",
        leg_a=_make_floating_leg(index=HENRY_HUB),
        leg_b=_make_floating_leg(index=ALGONQUIN),
        effective_date=date(2026, 1, 1),
        termination_date=date(2026, 12, 31),
    )
    assert isinstance(swap, Swap)


def test_basis_swap_pay_receive_legs():
    leg_a = _make_floating_leg(index=HENRY_HUB)
    leg_b = _make_floating_leg(index=ALGONQUIN)

    swap = BasisSwap(
        symbol="TEST",
        leg_a=leg_a,
        leg_b=leg_b,
        effective_date=date(2026, 1, 1),
        termination_date=date(2026, 12, 31),
    )
    assert swap.pay_leg is leg_a
    assert swap.receive_leg is leg_b


# ---------------------------------------------------------------------------
# _month_diff helper
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "start,end,expected",
    [
        (date(2026, 1, 1), date(2026, 12, 31), 11),
        (date(2026, 1, 1), date(2026, 1, 31), 0),
        (date(2026, 1, 1), date(2027, 1, 1), 12),
        (date(2026, 3, 1), date(2026, 6, 30), 3),
        (date(2025, 6, 1), date(2026, 6, 1), 12),
    ],
)
def test_month_diff(start, end, expected):
    assert _month_diff(start, end) == expected


# ---------------------------------------------------------------------------
# Frozen (immutability)
# ---------------------------------------------------------------------------


def test_swap_is_frozen():
    swap = FixedFloatSwap(
        symbol="FROZEN",
        fixed_leg=_make_fixed_leg(),
        floating_leg=_make_floating_leg(),
        effective_date=date(2026, 1, 1),
        termination_date=date(2026, 12, 31),
    )
    with pytest.raises(AttributeError):
        swap.symbol = "CHANGED"


def test_fixed_leg_is_frozen():
    leg = _make_fixed_leg()
    with pytest.raises(AttributeError):
        leg.fixed_price = _price_per_mmbtu(999.0)
