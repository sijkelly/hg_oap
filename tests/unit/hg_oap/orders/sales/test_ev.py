"""Tests for the EV (Expected Value) rate and calculation model."""

from datetime import date

import pytest

from hg_oap.orders.sales.ev import (
    EVCalculation,
    EVRate,
    InstrumentCategory,
    calculate_ev,
)
from hg_oap.units.default_unit_system import U
from hg_oap.units.quantity import Quantity


# ---------------------------------------------------------------------------
# InstrumentCategory enum
# ---------------------------------------------------------------------------


def test_instrument_category_count():
    assert len(InstrumentCategory) == 6


@pytest.mark.parametrize(
    "member,value",
    [
        (InstrumentCategory.FIXED_FLOAT_SWAP, "FixedFloatSwap"),
        (InstrumentCategory.BASIS_SWAP, "BasisSwap"),
        (InstrumentCategory.SWAPTION, "Swaption"),
        (InstrumentCategory.FORWARD, "Forward"),
        (InstrumentCategory.FUTURE, "Future"),
        (InstrumentCategory.OPTION, "Option"),
    ],
)
def test_instrument_category_values(member, value):
    assert member.value == value


# ---------------------------------------------------------------------------
# EVRate
# ---------------------------------------------------------------------------


def test_ev_rate_creation():
    rate = EVRate(
        instrument_category=InstrumentCategory.FIXED_FLOAT_SWAP,
        unit=U.MMBtu,
        rate_per_unit=0.02,
    )
    assert rate.instrument_category == InstrumentCategory.FIXED_FLOAT_SWAP
    assert rate.unit == U.MMBtu
    assert rate.rate_per_unit == 0.02
    assert rate.currency_symbol == "USD"
    assert rate.effective_date is None
    assert rate.expiry_date is None


def test_ev_rate_with_dates():
    rate = EVRate(
        instrument_category=InstrumentCategory.BASIS_SWAP,
        unit=U.kWh,
        rate_per_unit=0.015,
        currency_symbol="EUR",
        effective_date=date(2026, 1, 1),
        expiry_date=date(2026, 12, 31),
    )
    assert rate.effective_date == date(2026, 1, 1)
    assert rate.expiry_date == date(2026, 12, 31)
    assert rate.currency_symbol == "EUR"


def test_ev_rate_frozen():
    rate = EVRate(
        instrument_category=InstrumentCategory.FORWARD,
        unit=U.bbl,
        rate_per_unit=0.05,
    )
    with pytest.raises(AttributeError):
        rate.rate_per_unit = 0.10


def test_ev_rate_equality():
    rate1 = EVRate(
        instrument_category=InstrumentCategory.FIXED_FLOAT_SWAP,
        unit=U.MMBtu,
        rate_per_unit=0.02,
    )
    rate2 = EVRate(
        instrument_category=InstrumentCategory.FIXED_FLOAT_SWAP,
        unit=U.MMBtu,
        rate_per_unit=0.02,
    )
    assert rate1 == rate2


def test_ev_rate_different_units_not_equal():
    rate1 = EVRate(
        instrument_category=InstrumentCategory.FIXED_FLOAT_SWAP,
        unit=U.MMBtu,
        rate_per_unit=0.02,
    )
    rate2 = EVRate(
        instrument_category=InstrumentCategory.FIXED_FLOAT_SWAP,
        unit=U.kWh,
        rate_per_unit=0.02,
    )
    assert rate1 != rate2


# ---------------------------------------------------------------------------
# EVCalculation
# ---------------------------------------------------------------------------


def test_ev_calculation_creation():
    rate = EVRate(
        instrument_category=InstrumentCategory.FIXED_FLOAT_SWAP,
        unit=U.MMBtu,
        rate_per_unit=0.02,
    )
    qty = Quantity(qty=10000.0, unit=U.MMBtu)
    calc = EVCalculation(
        order_id="ORD-001",
        instrument_category=InstrumentCategory.FIXED_FLOAT_SWAP,
        ev_rate=rate,
        quantity=qty,
        ev_amount=200.0,
        ev_currency_symbol="USD",
    )
    assert calc.order_id == "ORD-001"
    assert calc.ev_amount == 200.0
    assert calc.ev_currency_symbol == "USD"


def test_ev_calculation_frozen():
    rate = EVRate(
        instrument_category=InstrumentCategory.FIXED_FLOAT_SWAP,
        unit=U.MMBtu,
        rate_per_unit=0.02,
    )
    qty = Quantity(qty=10000.0, unit=U.MMBtu)
    calc = EVCalculation(
        order_id="ORD-001",
        instrument_category=InstrumentCategory.FIXED_FLOAT_SWAP,
        ev_rate=rate,
        quantity=qty,
        ev_amount=200.0,
        ev_currency_symbol="USD",
    )
    with pytest.raises(AttributeError):
        calc.ev_amount = 999.0


# ---------------------------------------------------------------------------
# calculate_ev()
# ---------------------------------------------------------------------------


def test_calculate_ev_basic():
    rate = EVRate(
        instrument_category=InstrumentCategory.FIXED_FLOAT_SWAP,
        unit=U.MMBtu,
        rate_per_unit=0.02,
    )
    qty = Quantity(qty=10000.0, unit=U.MMBtu)
    result = calculate_ev("ORD-100", InstrumentCategory.FIXED_FLOAT_SWAP, qty, rate)

    assert isinstance(result, EVCalculation)
    assert result.order_id == "ORD-100"
    assert result.instrument_category == InstrumentCategory.FIXED_FLOAT_SWAP
    assert result.ev_rate == rate
    assert result.quantity == qty
    assert result.ev_amount == pytest.approx(200.0)
    assert result.ev_currency_symbol == "USD"


def test_calculate_ev_power_kwh():
    rate = EVRate(
        instrument_category=InstrumentCategory.FIXED_FLOAT_SWAP,
        unit=U.kWh,
        rate_per_unit=0.001,
    )
    qty = Quantity(qty=50000.0, unit=U.kWh)
    result = calculate_ev("ORD-200", InstrumentCategory.FIXED_FLOAT_SWAP, qty, rate)

    assert result.ev_amount == pytest.approx(50.0)


def test_calculate_ev_basis_swap_therm():
    rate = EVRate(
        instrument_category=InstrumentCategory.BASIS_SWAP,
        unit=U.therm,
        rate_per_unit=0.005,
    )
    qty = Quantity(qty=100000.0, unit=U.therm)
    result = calculate_ev("ORD-300", InstrumentCategory.BASIS_SWAP, qty, rate)

    assert result.ev_amount == pytest.approx(500.0)
    assert result.instrument_category == InstrumentCategory.BASIS_SWAP


def test_calculate_ev_oil_barrel():
    rate = EVRate(
        instrument_category=InstrumentCategory.FORWARD,
        unit=U.bbl,
        rate_per_unit=0.10,
    )
    qty = Quantity(qty=1000.0, unit=U.bbl)
    result = calculate_ev("ORD-400", InstrumentCategory.FORWARD, qty, rate)

    assert result.ev_amount == pytest.approx(100.0)


def test_calculate_ev_metric_tonne():
    rate = EVRate(
        instrument_category=InstrumentCategory.FUTURE,
        unit=U.mt,
        rate_per_unit=0.50,
    )
    qty = Quantity(qty=500.0, unit=U.mt)
    result = calculate_ev("ORD-500", InstrumentCategory.FUTURE, qty, rate)

    assert result.ev_amount == pytest.approx(250.0)


def test_calculate_ev_category_mismatch():
    rate = EVRate(
        instrument_category=InstrumentCategory.FIXED_FLOAT_SWAP,
        unit=U.MMBtu,
        rate_per_unit=0.02,
    )
    qty = Quantity(qty=10000.0, unit=U.MMBtu)
    with pytest.raises(ValueError, match="does not match order instrument category"):
        calculate_ev("ORD-ERR", InstrumentCategory.BASIS_SWAP, qty, rate)


def test_calculate_ev_unit_mismatch():
    rate = EVRate(
        instrument_category=InstrumentCategory.FIXED_FLOAT_SWAP,
        unit=U.MMBtu,
        rate_per_unit=0.02,
    )
    qty = Quantity(qty=10000.0, unit=U.kWh)
    with pytest.raises(ValueError, match="does not match quantity unit"):
        calculate_ev("ORD-ERR", InstrumentCategory.FIXED_FLOAT_SWAP, qty, rate)


def test_calculate_ev_zero_quantity():
    rate = EVRate(
        instrument_category=InstrumentCategory.FIXED_FLOAT_SWAP,
        unit=U.MMBtu,
        rate_per_unit=0.02,
    )
    qty = Quantity(qty=0.0, unit=U.MMBtu)
    result = calculate_ev("ORD-ZERO", InstrumentCategory.FIXED_FLOAT_SWAP, qty, rate)

    assert result.ev_amount == pytest.approx(0.0)


def test_calculate_ev_preserves_currency():
    rate = EVRate(
        instrument_category=InstrumentCategory.OPTION,
        unit=U.MWh,
        rate_per_unit=0.03,
        currency_symbol="GBP",
    )
    qty = Quantity(qty=5000.0, unit=U.MWh)
    result = calculate_ev("ORD-GBP", InstrumentCategory.OPTION, qty, rate)

    assert result.ev_currency_symbol == "GBP"
    assert result.ev_amount == pytest.approx(150.0)
