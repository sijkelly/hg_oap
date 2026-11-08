"""Tests for US natural gas definitions — hubs and location-qualified assets."""
import pytest

from hg_oap.assets.location import GasHub, Location, LocationType
from hg_oap.impl.assets.commodities import Energy
from hg_oap.impl.assets.us_natural_gas import NaturalGas, USGasHubs, USNaturalGasAssets
from hg_oap.units.default_unit_system import U


# ===========================================================================
# USGasHubs
# ===========================================================================


def test_us_gas_hubs_count():
    """Verify all expected hubs are defined."""
    assert len(USGasHubs) >= 15


# ---------------------------------------------------------------------------
# All members are GasHub instances
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("hub_member", list(USGasHubs))
def test_all_members_are_gas_hubs(hub_member):
    hub = hub_member.value
    assert isinstance(hub, GasHub)
    assert isinstance(hub, Location)


# ---------------------------------------------------------------------------
# All members have required fields populated
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("hub_member", list(USGasHubs))
def test_all_hubs_have_symbol(hub_member):
    assert hub_member.value.symbol


@pytest.mark.parametrize("hub_member", list(USGasHubs))
def test_all_hubs_have_name(hub_member):
    assert hub_member.value.name


@pytest.mark.parametrize("hub_member", list(USGasHubs))
def test_all_hubs_have_region(hub_member):
    assert hub_member.value.region


@pytest.mark.parametrize("hub_member", list(USGasHubs))
def test_all_hubs_default_to_mmbtu(hub_member):
    assert hub_member.value.default_unit == U.MMBtu


# ---------------------------------------------------------------------------
# Specific hub spot-checks
# ---------------------------------------------------------------------------


def test_henry_hub():
    hh = USGasHubs.HENRY_HUB.value
    assert hh.symbol == "HH"
    assert hh.name == "Henry Hub"
    assert hh.location_type == LocationType.HUB
    assert hh.pipeline == "Sabine Pipe Line"
    assert hh.state == "LA"
    assert hh.region == "US Gulf Coast"


def test_algonquin_citygate():
    agt = USGasHubs.ALGONQUIN_CITYGATE.value
    assert agt.symbol == "AGT"
    assert agt.location_type == LocationType.CITYGATE
    assert agt.state == "MA"


def test_waha():
    waha = USGasHubs.WAHA.value
    assert waha.symbol == "WAHA"
    assert waha.location_type == LocationType.HUB
    assert waha.state == "TX"
    assert waha.region == "US Permian Basin"


def test_chicago_citygate():
    cgt = USGasHubs.CHICAGO_CITYGATE.value
    assert cgt.symbol == "CGT"
    assert cgt.location_type == LocationType.CITYGATE
    assert cgt.state == "IL"


def test_socal_citygate():
    scg = USGasHubs.SOCAL_CITYGATE.value
    assert scg.symbol == "SCG"
    assert scg.location_type == LocationType.CITYGATE
    assert scg.state == "CA"


# ---------------------------------------------------------------------------
# Unique hub symbols
# ---------------------------------------------------------------------------


def test_unique_hub_symbols():
    symbols = [h.value.symbol for h in USGasHubs]
    assert len(symbols) == len(set(symbols)), "Duplicate symbols found"


# ===========================================================================
# NaturalGas class
# ===========================================================================


def test_natural_gas_is_energy():
    hh = USNaturalGasAssets.NG_HENRY_HUB.value
    assert isinstance(hh, NaturalGas)
    assert isinstance(hh, Energy)


def test_natural_gas_has_location():
    hh = USNaturalGasAssets.NG_HENRY_HUB.value
    assert isinstance(hh.location, GasHub)


def test_natural_gas_default_unit_mmbtu():
    hh = USNaturalGasAssets.NG_HENRY_HUB.value
    assert hh.default_unit == U.MMBtu


# ===========================================================================
# USNaturalGasAssets — Enum completeness
# ===========================================================================


def test_us_natural_gas_assets_count():
    assert len(USNaturalGasAssets) == 15


@pytest.mark.parametrize("asset_member", list(USNaturalGasAssets))
def test_all_members_are_natural_gas(asset_member):
    asset = asset_member.value
    assert isinstance(asset, NaturalGas)
    assert isinstance(asset, Energy)


@pytest.mark.parametrize("asset_member", list(USNaturalGasAssets))
def test_all_assets_have_symbol(asset_member):
    assert asset_member.value.symbol


@pytest.mark.parametrize("asset_member", list(USNaturalGasAssets))
def test_all_assets_have_name(asset_member):
    assert asset_member.value.name


@pytest.mark.parametrize("asset_member", list(USNaturalGasAssets))
def test_all_assets_have_location(asset_member):
    assert isinstance(asset_member.value.location, GasHub)


@pytest.mark.parametrize("asset_member", list(USNaturalGasAssets))
def test_all_assets_default_to_mmbtu(asset_member):
    assert asset_member.value.default_unit == U.MMBtu


# ---------------------------------------------------------------------------
# Each asset references the correct hub
# ---------------------------------------------------------------------------


def test_henry_hub_asset():
    hh = USNaturalGasAssets.NG_HENRY_HUB.value
    assert hh.symbol == "NG_HH"
    assert hh.name == "Natural Gas Henry Hub"
    assert hh.location is USGasHubs.HENRY_HUB.value
    assert hh.location.state == "LA"


def test_algonquin_asset():
    agt = USNaturalGasAssets.NG_ALGONQUIN.value
    assert agt.symbol == "NG_AGT"
    assert agt.location is USGasHubs.ALGONQUIN_CITYGATE.value
    assert agt.location.location_type == LocationType.CITYGATE


def test_waha_asset():
    waha = USNaturalGasAssets.NG_WAHA.value
    assert waha.symbol == "NG_WAHA"
    assert waha.location is USGasHubs.WAHA.value
    assert waha.location.state == "TX"


def test_chicago_asset():
    cgt = USNaturalGasAssets.NG_CHICAGO.value
    assert cgt.symbol == "NG_CGT"
    assert cgt.location is USGasHubs.CHICAGO_CITYGATE.value


def test_socal_asset():
    scg = USNaturalGasAssets.NG_SOCAL.value
    assert scg.symbol == "NG_SCG"
    assert scg.location is USGasHubs.SOCAL_CITYGATE.value


def test_dominion_south_asset():
    dom = USNaturalGasAssets.NG_DOMINION_SOUTH.value
    assert dom.symbol == "NG_DOM_S"
    assert dom.location is USGasHubs.DOMINION_SOUTH.value


# ---------------------------------------------------------------------------
# Unique asset symbols
# ---------------------------------------------------------------------------


def test_unique_asset_symbols():
    symbols = [a.value.symbol for a in USNaturalGasAssets]
    assert len(symbols) == len(set(symbols)), "Duplicate symbols found"


# ---------------------------------------------------------------------------
# Frozen (immutability)
# ---------------------------------------------------------------------------


def test_natural_gas_is_frozen():
    hh = USNaturalGasAssets.NG_HENRY_HUB.value
    with pytest.raises(AttributeError):
        hh.symbol = "CHANGED"
