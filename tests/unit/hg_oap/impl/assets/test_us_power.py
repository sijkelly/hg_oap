"""Tests for US power market definitions — nodes, delivery profiles, and assets."""
import pytest

from hg_oap.assets.location import (
    DeliveryProfile,
    DeliveryType,
    Location,
    LocationType,
    PowerNode,
)
from hg_oap.impl.assets.commodities import Energy
from hg_oap.impl.assets.us_power import (
    ElectricPower,
    USDeliveryProfiles,
    USPowerAssets,
    USPowerNodes,
)
from hg_oap.units.default_unit_system import U


# ===========================================================================
# USPowerNodes
# ===========================================================================


def test_us_power_nodes_count():
    """Verify all expected nodes are defined."""
    assert len(USPowerNodes) >= 20


# ---------------------------------------------------------------------------
# All members are PowerNode instances
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("node_member", list(USPowerNodes))
def test_all_members_are_power_nodes(node_member):
    node = node_member.value
    assert isinstance(node, PowerNode)
    assert isinstance(node, Location)


@pytest.mark.parametrize("node_member", list(USPowerNodes))
def test_all_nodes_have_symbol(node_member):
    assert node_member.value.symbol


@pytest.mark.parametrize("node_member", list(USPowerNodes))
def test_all_nodes_have_name(node_member):
    assert node_member.value.name


@pytest.mark.parametrize("node_member", list(USPowerNodes))
def test_all_nodes_default_to_mwh(node_member):
    assert node_member.value.default_unit == U.MWh


# ---------------------------------------------------------------------------
# ISO coverage
# ---------------------------------------------------------------------------


def test_isos_covered():
    isos = {n.value.iso for n in USPowerNodes if n.value.iso}
    expected = {"PJM", "ERCOT", "NYISO", "ISO-NE", "MISO", "SPP", "CAISO"}
    assert expected.issubset(isos), f"Missing ISOs: {expected - isos}"


# ---------------------------------------------------------------------------
# Specific node spot-checks
# ---------------------------------------------------------------------------


def test_pjm_western_hub():
    pjm = USPowerNodes.PJM_WEST.value
    assert pjm.symbol == "PJM_WEST"
    assert pjm.name == "PJM Western Hub"
    assert pjm.iso == "PJM"
    assert pjm.nerc_region == "RFC"
    assert pjm.location_type == LocationType.HUB


def test_ercot_north():
    ercot = USPowerNodes.ERCOT_NORTH.value
    assert ercot.symbol == "ERCOT_N"
    assert ercot.iso == "ERCOT"
    assert ercot.nerc_region == "TRE"
    assert ercot.location_type == LocationType.HUB


def test_nyiso_zone_j():
    nyiso = USPowerNodes.NYISO_ZONE_J.value
    assert nyiso.symbol == "NYISO_J"
    assert nyiso.iso == "NYISO"
    assert nyiso.nerc_region == "NPCC"
    assert nyiso.location_type == LocationType.ZONE


def test_isone_mass_hub():
    isone = USPowerNodes.ISONE_MASS_HUB.value
    assert isone.symbol == "ISONE_MH"
    assert isone.iso == "ISO-NE"
    assert isone.location_type == LocationType.HUB


def test_miso_indiana():
    miso = USPowerNodes.MISO_INDIANA.value
    assert miso.symbol == "MISO_IN"
    assert miso.iso == "MISO"


def test_caiso_sp15():
    sp15 = USPowerNodes.CAISO_SP15.value
    assert sp15.symbol == "SP15"
    assert sp15.iso == "CAISO"
    assert sp15.nerc_region == "WECC"


def test_mid_columbia():
    mid_c = USPowerNodes.MID_C.value
    assert mid_c.symbol == "MID_C"
    assert mid_c.iso == ""
    assert mid_c.nerc_region == "WECC"


# ---------------------------------------------------------------------------
# Unique node symbols
# ---------------------------------------------------------------------------


def test_unique_node_symbols():
    symbols = [n.value.symbol for n in USPowerNodes]
    assert len(symbols) == len(set(symbols)), "Duplicate symbols found"


# ===========================================================================
# USDeliveryProfiles
# ===========================================================================


def test_delivery_profiles_count():
    assert len(USDeliveryProfiles) == 4


@pytest.mark.parametrize("profile_member", list(USDeliveryProfiles))
def test_all_profiles_are_delivery_profiles(profile_member):
    assert isinstance(profile_member.value, DeliveryProfile)


# ---------------------------------------------------------------------------
# Around-the-Clock (7x24)
# ---------------------------------------------------------------------------


def test_atc_profile():
    atc = USDeliveryProfiles.ATC.value
    assert atc.symbol == "7x24"
    assert atc.delivery_type == DeliveryType.AROUND_THE_CLOCK
    assert atc.hours == ()
    assert atc.weekdays == ()
    assert atc.exclude_nerc_holidays is False


# ---------------------------------------------------------------------------
# Peak (5x16)
# ---------------------------------------------------------------------------


def test_peak_profile():
    peak = USDeliveryProfiles.PEAK.value
    assert peak.symbol == "5x16"
    assert peak.delivery_type == DeliveryType.ON_PEAK
    assert peak.exclude_nerc_holidays is True


def test_peak_hours():
    peak = USDeliveryProfiles.PEAK.value
    assert len(peak.hours) == 16
    assert peak.hours == tuple(range(7, 23))


def test_peak_weekdays():
    peak = USDeliveryProfiles.PEAK.value
    assert peak.weekdays == (1, 2, 3, 4, 5)


# ---------------------------------------------------------------------------
# Off-Peak
# ---------------------------------------------------------------------------


def test_off_peak_profile():
    off_peak = USDeliveryProfiles.OFF_PEAK.value
    assert off_peak.symbol == "OffPk"
    assert off_peak.delivery_type == DeliveryType.OFF_PEAK
    assert off_peak.exclude_nerc_holidays is False


def test_off_peak_hours():
    off_peak = USDeliveryProfiles.OFF_PEAK.value
    expected_hours = tuple(range(1, 7)) + (23, 24)
    assert off_peak.hours == expected_hours
    assert len(off_peak.hours) == 8


# ---------------------------------------------------------------------------
# Wrap
# ---------------------------------------------------------------------------


def test_wrap_profile():
    wrap = USDeliveryProfiles.WRAP.value
    assert wrap.symbol == "Wrap"
    assert wrap.delivery_type == DeliveryType.WRAP


# ---------------------------------------------------------------------------
# Peak + Off-Peak cover all hours
# ---------------------------------------------------------------------------


def test_peak_and_off_peak_cover_all_hours():
    peak = USDeliveryProfiles.PEAK.value
    off_peak = USDeliveryProfiles.OFF_PEAK.value
    all_hours = set(peak.hours) | set(off_peak.hours)
    assert all_hours == set(range(1, 25)), "Peak + Off-Peak must cover all 24 hours"


# ===========================================================================
# ElectricPower class
# ===========================================================================


def test_electric_power_is_energy():
    pjm = USPowerAssets.PJM_WEST_ATC.value
    assert isinstance(pjm, ElectricPower)
    assert isinstance(pjm, Energy)


def test_electric_power_has_location():
    pjm = USPowerAssets.PJM_WEST_ATC.value
    assert isinstance(pjm.location, PowerNode)


def test_electric_power_has_delivery_profile():
    pjm = USPowerAssets.PJM_WEST_PEAK.value
    assert isinstance(pjm.delivery_profile, DeliveryProfile)


def test_electric_power_default_unit_mwh():
    pjm = USPowerAssets.PJM_WEST_ATC.value
    assert pjm.default_unit == U.MWh


# ===========================================================================
# USPowerAssets — Enum completeness
# ===========================================================================


def test_us_power_assets_count():
    assert len(USPowerAssets) == 29


@pytest.mark.parametrize("asset_member", list(USPowerAssets))
def test_all_assets_are_electric_power(asset_member):
    asset = asset_member.value
    assert isinstance(asset, ElectricPower)
    assert isinstance(asset, Energy)


@pytest.mark.parametrize("asset_member", list(USPowerAssets))
def test_all_assets_have_symbol(asset_member):
    assert asset_member.value.symbol


@pytest.mark.parametrize("asset_member", list(USPowerAssets))
def test_all_assets_have_name(asset_member):
    assert asset_member.value.name


@pytest.mark.parametrize("asset_member", list(USPowerAssets))
def test_all_assets_have_location(asset_member):
    assert isinstance(asset_member.value.location, PowerNode)


@pytest.mark.parametrize("asset_member", list(USPowerAssets))
def test_all_assets_have_delivery_profile(asset_member):
    assert isinstance(asset_member.value.delivery_profile, DeliveryProfile)


@pytest.mark.parametrize("asset_member", list(USPowerAssets))
def test_all_assets_default_to_mwh(asset_member):
    assert asset_member.value.default_unit == U.MWh


# ---------------------------------------------------------------------------
# ATC vs Peak profile assignment
# ---------------------------------------------------------------------------


def _atc_members():
    return [m for m in USPowerAssets if m.name.endswith("_ATC")]


def _peak_members():
    return [m for m in USPowerAssets if m.name.endswith("_PEAK")]


@pytest.mark.parametrize("asset_member", _atc_members())
def test_atc_assets_use_atc_profile(asset_member):
    assert asset_member.value.delivery_profile.delivery_type == DeliveryType.AROUND_THE_CLOCK


@pytest.mark.parametrize("asset_member", _peak_members())
def test_peak_assets_use_peak_profile(asset_member):
    assert asset_member.value.delivery_profile.delivery_type == DeliveryType.ON_PEAK


# ---------------------------------------------------------------------------
# Specific asset spot-checks
# ---------------------------------------------------------------------------


def test_pjm_west_atc():
    pjm = USPowerAssets.PJM_WEST_ATC.value
    assert pjm.symbol == "PWR_PJM_WEST_7x24"
    assert pjm.location is USPowerNodes.PJM_WEST.value
    assert pjm.delivery_profile is USDeliveryProfiles.ATC.value


def test_pjm_west_peak():
    pjm = USPowerAssets.PJM_WEST_PEAK.value
    assert pjm.symbol == "PWR_PJM_WEST_5x16"
    assert pjm.location is USPowerNodes.PJM_WEST.value
    assert pjm.delivery_profile is USDeliveryProfiles.PEAK.value
    assert pjm.delivery_profile.exclude_nerc_holidays is True


def test_ercot_north_atc():
    ercot = USPowerAssets.ERCOT_N_ATC.value
    assert ercot.symbol == "PWR_ERCOT_N_7x24"
    assert ercot.location is USPowerNodes.ERCOT_NORTH.value
    assert ercot.location.iso == "ERCOT"


def test_nyiso_zone_j_peak():
    nyiso = USPowerAssets.NYISO_J_PEAK.value
    assert nyiso.symbol == "PWR_NYISO_J_5x16"
    assert nyiso.location is USPowerNodes.NYISO_ZONE_J.value
    assert nyiso.location.iso == "NYISO"


def test_isone_mass_hub_atc():
    isone = USPowerAssets.ISONE_MH_ATC.value
    assert isone.symbol == "PWR_ISONE_MH_7x24"
    assert isone.location is USPowerNodes.ISONE_MASS_HUB.value


def test_miso_indiana_peak():
    miso = USPowerAssets.MISO_IN_PEAK.value
    assert miso.symbol == "PWR_MISO_IN_5x16"
    assert miso.location is USPowerNodes.MISO_INDIANA.value


def test_sp15_atc():
    sp15 = USPowerAssets.SP15_ATC.value
    assert sp15.symbol == "PWR_SP15_7x24"
    assert sp15.location is USPowerNodes.CAISO_SP15.value


def test_mid_c_peak():
    mid_c = USPowerAssets.MID_C_PEAK.value
    assert mid_c.symbol == "PWR_MID_C_5x16"
    assert mid_c.location is USPowerNodes.MID_C.value


# ---------------------------------------------------------------------------
# ISO coverage via assets
# ---------------------------------------------------------------------------


def test_all_major_isos_have_assets():
    isos = {a.value.location.iso for a in USPowerAssets if a.value.location.iso}
    expected = {"PJM", "ERCOT", "NYISO", "ISO-NE", "MISO", "SPP", "CAISO"}
    assert expected.issubset(isos), f"Missing ISOs: {expected - isos}"


# ---------------------------------------------------------------------------
# Unique asset symbols
# ---------------------------------------------------------------------------


def test_unique_asset_symbols():
    symbols = [a.value.symbol for a in USPowerAssets]
    assert len(symbols) == len(set(symbols)), "Duplicate symbols found"


# ---------------------------------------------------------------------------
# Frozen (immutability)
# ---------------------------------------------------------------------------


def test_electric_power_is_frozen():
    pjm = USPowerAssets.PJM_WEST_ATC.value
    with pytest.raises(AttributeError):
        pjm.symbol = "CHANGED"


# ---------------------------------------------------------------------------
# Ad-hoc creation (not from enum)
# ---------------------------------------------------------------------------


def test_custom_electric_power_creation():
    """Verify users can create products at run time for less-liquid combos."""
    custom = ElectricPower(
        symbol="PWR_ERCOT_W_OffPk",
        name="ERCOT West Off-Peak",
        location=USPowerNodes.ERCOT_WEST.value,
        delivery_profile=USDeliveryProfiles.OFF_PEAK.value,
    )
    assert custom.symbol == "PWR_ERCOT_W_OffPk"
    assert custom.location.iso == "ERCOT"
    assert custom.delivery_profile.delivery_type == DeliveryType.OFF_PEAK
