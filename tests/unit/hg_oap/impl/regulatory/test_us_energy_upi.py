"""Tests for UPI classification of US energy commodity swaps."""
from datetime import date

import pytest

from hg_oap.impl.assets.currency import Currencies
from hg_oap.impl.regulatory.us_energy_upi import (
    UPI_COMMODITY_SWAP_PREFIX,
    classify_energy_swap_upi,
)
from hg_oap.instruments.index import Index
from hg_oap.instruments.swap import (
    BasisSwap,
    FixedFloatSwap,
    FixedLeg,
    FloatingLeg,
    PaymentFrequency,
    SwapSettlementMethod,
)
from hg_oap.units.default_unit_system import U
from hg_oap.units.quantity import Quantity


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def usd():
    return Currencies.USD.value


@pytest.fixture()
def hh_index():
    return Index(symbol="NATURAL_GAS-HENRY_HUB")


@pytest.fixture()
def algonquin_index():
    return Index(symbol="NATURAL_GAS-ALGONQUIN")


@pytest.fixture()
def pjm_index():
    return Index(symbol="ELECTRIC_POWER-PJM_WEST")


@pytest.fixture()
def fixed_float_gas_swap(usd, hh_index):
    return FixedFloatSwap(
        symbol="NG_HH_CAL26",
        fixed_leg=FixedLeg(
            fixed_price=Quantity(qty=3.50, unit=U.MMBtu),
            notional_quantity=Quantity(qty=10000.0, unit=U.MMBtu),
            currency=usd,
        ),
        floating_leg=FloatingLeg(
            index=hh_index,
            notional_quantity=Quantity(qty=10000.0, unit=U.MMBtu),
            currency=usd,
        ),
        effective_date=date(2026, 1, 1),
        termination_date=date(2026, 12, 31),
    )


@pytest.fixture()
def fixed_float_power_swap(usd, pjm_index):
    return FixedFloatSwap(
        symbol="PWR_PJM_CAL26",
        fixed_leg=FixedLeg(
            fixed_price=Quantity(qty=45.00, unit=U.MWh),
            notional_quantity=Quantity(qty=50.0, unit=U.MWh),
            currency=usd,
        ),
        floating_leg=FloatingLeg(
            index=pjm_index,
            notional_quantity=Quantity(qty=50.0, unit=U.MWh),
            currency=usd,
        ),
        effective_date=date(2026, 1, 1),
        termination_date=date(2026, 12, 31),
    )


@pytest.fixture()
def physical_gas_swap(usd, hh_index):
    return FixedFloatSwap(
        symbol="NG_HH_PHYS_CAL26",
        fixed_leg=FixedLeg(
            fixed_price=Quantity(qty=3.50, unit=U.MMBtu),
            notional_quantity=Quantity(qty=10000.0, unit=U.MMBtu),
            currency=usd,
        ),
        floating_leg=FloatingLeg(
            index=hh_index,
            notional_quantity=Quantity(qty=10000.0, unit=U.MMBtu),
            currency=usd,
        ),
        effective_date=date(2026, 1, 1),
        termination_date=date(2026, 12, 31),
        settlement_method=SwapSettlementMethod.PHYSICAL,
    )


@pytest.fixture()
def basis_swap(usd, hh_index, algonquin_index):
    return BasisSwap(
        symbol="NG_HH_ALG_CAL26",
        leg_a=FloatingLeg(
            index=hh_index,
            notional_quantity=Quantity(qty=10000.0, unit=U.MMBtu),
            currency=usd,
        ),
        leg_b=FloatingLeg(
            index=algonquin_index,
            notional_quantity=Quantity(qty=10000.0, unit=U.MMBtu),
            currency=usd,
            spread=Quantity(qty=0.75, unit=U.MMBtu),
        ),
        effective_date=date(2026, 1, 1),
        termination_date=date(2026, 12, 31),
    )


# ===========================================================================
# UPI Classification Tests
# ===========================================================================


def test_upi_prefix():
    assert UPI_COMMODITY_SWAP_PREFIX == "QC"


def test_classify_fixed_float_gas_swap(fixed_float_gas_swap):
    upi = classify_energy_swap_upi(fixed_float_gas_swap)
    assert upi.startswith("QC")
    assert "FXFL" in upi
    assert "NATURAL_GAS-HENRY_HUB" in upi
    assert upi.endswith("_FI")


def test_classify_fixed_float_power_swap(fixed_float_power_swap):
    upi = classify_energy_swap_upi(fixed_float_power_swap)
    assert upi.startswith("QC")
    assert "FXFL" in upi
    assert "ELECTRIC_POWER-PJM_WEST" in upi
    assert upi.endswith("_FI")


def test_classify_physical_settlement(physical_gas_swap):
    upi = classify_energy_swap_upi(physical_gas_swap)
    assert upi.endswith("_PH")


def test_classify_basis_swap(basis_swap):
    upi = classify_energy_swap_upi(basis_swap)
    assert upi.startswith("QC")
    assert "BSIS" in upi
    assert "NATURAL_GAS-HENRY_HUB" in upi
    assert upi.endswith("_FI")


def test_classify_different_swaps_produce_different_upis(fixed_float_gas_swap, basis_swap):
    upi_ff = classify_energy_swap_upi(fixed_float_gas_swap)
    upi_bs = classify_energy_swap_upi(basis_swap)
    assert upi_ff != upi_bs


def test_classify_gas_vs_power_produce_different_upis(fixed_float_gas_swap, fixed_float_power_swap):
    upi_gas = classify_energy_swap_upi(fixed_float_gas_swap)
    upi_pwr = classify_energy_swap_upi(fixed_float_power_swap)
    assert upi_gas != upi_pwr


def test_classify_financial_vs_physical_produce_different_upis(fixed_float_gas_swap, physical_gas_swap):
    upi_fi = classify_energy_swap_upi(fixed_float_gas_swap)
    upi_ph = classify_energy_swap_upi(physical_gas_swap)
    assert upi_fi != upi_ph
