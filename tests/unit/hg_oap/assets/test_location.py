"""Tests for the Location, GasHub, PowerNode, and DeliveryProfile base classes."""
from dataclasses import FrozenInstanceError

import pytest

from hg_oap.assets.location import (
    DeliveryProfile,
    DeliveryType,
    GasHub,
    Location,
    LocationType,
    PowerNode,
)
from hg_oap.units.default_unit_system import U


# ---------------------------------------------------------------------------
# LocationType enum
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "member,value",
    [
        (LocationType.HUB, "Hub"),
        (LocationType.ZONE, "Zone"),
        (LocationType.NODE, "Node"),
        (LocationType.CITYGATE, "Citygate"),
        (LocationType.POOL, "Pool"),
        (LocationType.INTERCONNECT, "Interconnect"),
        (LocationType.BORDER, "Border"),
    ],
)
def test_location_type_values(member, value):
    assert member.value == value


# ---------------------------------------------------------------------------
# DeliveryType enum
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "member,value",
    [
        (DeliveryType.AROUND_THE_CLOCK, "7x24"),
        (DeliveryType.ON_PEAK, "Peak"),
        (DeliveryType.OFF_PEAK, "Off-Peak"),
        (DeliveryType.ON_PEAK_WEEKDAY, "5x16"),
        (DeliveryType.WRAP, "Wrap"),
        (DeliveryType.CUSTOM, "Custom"),
    ],
)
def test_delivery_type_values(member, value):
    assert member.value == value


# ---------------------------------------------------------------------------
# Location base class
# ---------------------------------------------------------------------------


def test_location_creation():
    loc = Location(
        symbol="TEST",
        name="Test Location",
        location_type=LocationType.HUB,
        region="US Test",
    )
    assert loc.symbol == "TEST"
    assert loc.name == "Test Location"
    assert loc.location_type == LocationType.HUB
    assert loc.region == "US Test"


def test_location_default_unit_is_none():
    loc = Location(
        symbol="TEST",
        name="Test",
        location_type=LocationType.HUB,
    )
    assert loc.default_unit == U.NONE


def test_location_optional_region():
    loc = Location(
        symbol="TEST",
        name="Test",
        location_type=LocationType.HUB,
    )
    assert loc.region is None


def test_location_is_frozen():
    loc = Location(
        symbol="TEST",
        name="Test",
        location_type=LocationType.HUB,
    )
    with pytest.raises((AttributeError, FrozenInstanceError)):
        loc.symbol = "CHANGED"


# ---------------------------------------------------------------------------
# GasHub
# ---------------------------------------------------------------------------


def test_gas_hub_creation():
    hub = GasHub(
        symbol="HH",
        name="Henry Hub",
        location_type=LocationType.HUB,
        region="US Gulf Coast",
        pipeline="Sabine Pipe Line",
        state="LA",
    )
    assert hub.symbol == "HH"
    assert hub.name == "Henry Hub"
    assert hub.pipeline == "Sabine Pipe Line"
    assert hub.state == "LA"


def test_gas_hub_inherits_location():
    hub = GasHub(
        symbol="HH",
        name="Henry Hub",
        location_type=LocationType.HUB,
    )
    assert isinstance(hub, Location)


def test_gas_hub_default_unit_is_mmbtu():
    hub = GasHub(
        symbol="HH",
        name="Henry Hub",
        location_type=LocationType.HUB,
    )
    assert hub.default_unit == U.MMBtu


def test_gas_hub_optional_fields():
    hub = GasHub(
        symbol="TEST",
        name="Test Hub",
        location_type=LocationType.HUB,
    )
    assert hub.pipeline is None
    assert hub.state is None


def test_gas_hub_is_frozen():
    hub = GasHub(
        symbol="HH",
        name="Henry Hub",
        location_type=LocationType.HUB,
    )
    with pytest.raises((AttributeError, FrozenInstanceError)):
        hub.name = "Changed"


# ---------------------------------------------------------------------------
# PowerNode
# ---------------------------------------------------------------------------


def test_power_node_creation():
    node = PowerNode(
        symbol="PJM_WEST",
        name="PJM Western Hub",
        location_type=LocationType.HUB,
        region="PJM",
        iso="PJM",
        nerc_region="RFC",
    )
    assert node.symbol == "PJM_WEST"
    assert node.name == "PJM Western Hub"
    assert node.iso == "PJM"
    assert node.nerc_region == "RFC"


def test_power_node_inherits_location():
    node = PowerNode(
        symbol="PJM_WEST",
        name="PJM Western Hub",
        location_type=LocationType.HUB,
        iso="PJM",
    )
    assert isinstance(node, Location)


def test_power_node_default_unit_is_mwh():
    node = PowerNode(
        symbol="PJM_WEST",
        name="PJM Western Hub",
        location_type=LocationType.HUB,
        iso="PJM",
    )
    assert node.default_unit == U.MWh


def test_power_node_optional_nerc_region():
    node = PowerNode(
        symbol="TEST",
        name="Test Node",
        location_type=LocationType.HUB,
        iso="TEST",
    )
    assert node.nerc_region is None


def test_power_node_is_frozen():
    node = PowerNode(
        symbol="TEST",
        name="Test",
        location_type=LocationType.HUB,
        iso="TEST",
    )
    with pytest.raises((AttributeError, FrozenInstanceError)):
        node.iso = "CHANGED"


# ---------------------------------------------------------------------------
# DeliveryProfile
# ---------------------------------------------------------------------------


def test_delivery_profile_creation():
    profile = DeliveryProfile(
        symbol="5x16",
        name="Peak",
        delivery_type=DeliveryType.ON_PEAK,
        hours=tuple(range(7, 23)),
        weekdays=(1, 2, 3, 4, 5),
        exclude_nerc_holidays=True,
    )
    assert profile.symbol == "5x16"
    assert profile.name == "Peak"
    assert profile.delivery_type == DeliveryType.ON_PEAK
    assert len(profile.hours) == 16
    assert len(profile.weekdays) == 5
    assert profile.exclude_nerc_holidays is True


def test_delivery_profile_defaults():
    profile = DeliveryProfile(
        symbol="7x24",
        name="ATC",
        delivery_type=DeliveryType.AROUND_THE_CLOCK,
    )
    assert profile.hours == ()
    assert profile.weekdays == ()
    assert profile.exclude_nerc_holidays is False


def test_delivery_profile_is_frozen():
    profile = DeliveryProfile(
        symbol="7x24",
        name="ATC",
        delivery_type=DeliveryType.AROUND_THE_CLOCK,
    )
    with pytest.raises((AttributeError, FrozenInstanceError)):
        profile.symbol = "CHANGED"
