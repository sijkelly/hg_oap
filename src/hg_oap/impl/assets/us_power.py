"""
US power market definitions — nodes, delivery profiles, and tradable products.

Defines the major pricing nodes and trading hubs used in the US
wholesale electricity market, organised by ISO/RTO.  Also defines
standard delivery profiles (Peak, Off-Peak, 7x24) based on NERC
conventions.

In the wholesale electricity market, a tradable power product is defined
by three dimensions:

1. **Location** — the ISO/RTO pricing node or hub (e.g. PJM Western Hub).
2. **Delivery profile** — *when* power is delivered (e.g. Peak 5x16, Off-Peak,
   or Around-the-Clock 7x24).
3. **Delivery period** — the calendar month(s) or strip (handled at the
   instrument level, not here).

Each :class:`ElectricPower` asset pairs a
:class:`~hg_oap.assets.location.PowerNode` with a
:class:`~hg_oap.assets.location.DeliveryProfile`, producing a unique product
that can serve as the underlyer for swaps, futures, and indices.

NERC Peak hours: Hours Ending 07-22 (06:00-22:00 local),
Monday-Friday, excluding NERC holidays.
"""
from dataclasses import dataclass
from enum import Enum

from hg_oap.assets.location import (
    DeliveryProfile,
    DeliveryType,
    LocationType,
    PowerNode,
)
from hg_oap.impl.assets.commodities import Energy
from hg_oap.units.default_unit_system import U
from hg_oap.units.unit import Unit

__all__ = (
    "ElectricPower",
    "USDeliveryProfiles",
    "USPowerAssets",
    "USPowerNodes",
)


# ---------------------------------------------------------------------------
# Standard NERC delivery profiles
# ---------------------------------------------------------------------------

# Peak hours: HE07 through HE22 (i.e. 6 AM to 10 PM)
_PEAK_HOURS = tuple(range(7, 23))
# Off-Peak hours: HE01-HE06 + HE23-HE24
_OFF_PEAK_HOURS = tuple(range(1, 7)) + (23, 24)
# Weekdays: Monday (1) through Friday (5)
_WEEKDAYS = (1, 2, 3, 4, 5)
# All days: Monday (1) through Sunday (7)
_ALL_DAYS = (1, 2, 3, 4, 5, 6, 7)
# Weekend days: Saturday (6) and Sunday (7)
_WEEKEND_DAYS = (6, 7)


class USDeliveryProfiles(Enum):
    """Standard US power delivery profiles (NERC conventions)."""

    ATC = DeliveryProfile(
        symbol="7x24",
        name="Around the Clock",
        delivery_type=DeliveryType.AROUND_THE_CLOCK,
        hours=(),
        weekdays=(),
        exclude_nerc_holidays=False,
    )
    PEAK = DeliveryProfile(
        symbol="5x16",
        name="Peak (5x16)",
        delivery_type=DeliveryType.ON_PEAK,
        hours=_PEAK_HOURS,
        weekdays=_WEEKDAYS,
        exclude_nerc_holidays=True,
    )
    OFF_PEAK = DeliveryProfile(
        symbol="OffPk",
        name="Off-Peak",
        delivery_type=DeliveryType.OFF_PEAK,
        hours=_OFF_PEAK_HOURS,
        weekdays=_ALL_DAYS,
        exclude_nerc_holidays=False,
    )
    WRAP = DeliveryProfile(
        symbol="Wrap",
        name="Wrap (2x16 + 7x8)",
        delivery_type=DeliveryType.WRAP,
        hours=(),
        weekdays=(),
        exclude_nerc_holidays=False,
    )


# ---------------------------------------------------------------------------
# US Power Nodes / Hubs by ISO/RTO
# ---------------------------------------------------------------------------


class USPowerNodes(Enum):
    """Major US wholesale power pricing nodes and trading hubs."""

    # -------------------------------------------------------------------
    # PJM Interconnection
    # -------------------------------------------------------------------
    PJM_WEST = PowerNode(
        symbol="PJM_WEST",
        name="PJM Western Hub",
        location_type=LocationType.HUB,
        region="PJM",
        iso="PJM",
        nerc_region="RFC",
    )
    PJM_AEP_DAYTON = PowerNode(
        symbol="PJM_AD",
        name="PJM AEP Dayton Hub",
        location_type=LocationType.HUB,
        region="PJM",
        iso="PJM",
        nerc_region="RFC",
    )
    PJM_CHICAGO = PowerNode(
        symbol="PJM_NI",
        name="PJM Northern Illinois Hub (NI Hub)",
        location_type=LocationType.HUB,
        region="PJM",
        iso="PJM",
        nerc_region="RFC",
    )
    PJM_JCPL = PowerNode(
        symbol="PJM_JCPL",
        name="PJM JCPL Zone",
        location_type=LocationType.ZONE,
        region="PJM",
        iso="PJM",
        nerc_region="RFC",
    )

    # -------------------------------------------------------------------
    # Electric Reliability Council of Texas
    # -------------------------------------------------------------------
    ERCOT_NORTH = PowerNode(
        symbol="ERCOT_N",
        name="ERCOT North Hub",
        location_type=LocationType.HUB,
        region="ERCOT",
        iso="ERCOT",
        nerc_region="TRE",
    )
    ERCOT_SOUTH = PowerNode(
        symbol="ERCOT_S",
        name="ERCOT South Hub",
        location_type=LocationType.HUB,
        region="ERCOT",
        iso="ERCOT",
        nerc_region="TRE",
    )
    ERCOT_WEST = PowerNode(
        symbol="ERCOT_W",
        name="ERCOT West Hub",
        location_type=LocationType.HUB,
        region="ERCOT",
        iso="ERCOT",
        nerc_region="TRE",
    )
    ERCOT_HOUSTON = PowerNode(
        symbol="ERCOT_H",
        name="ERCOT Houston Hub",
        location_type=LocationType.HUB,
        region="ERCOT",
        iso="ERCOT",
        nerc_region="TRE",
    )

    # -------------------------------------------------------------------
    # New York Independent System Operator
    # -------------------------------------------------------------------
    NYISO_ZONE_A = PowerNode(
        symbol="NYISO_A",
        name="NYISO Zone A (West)",
        location_type=LocationType.ZONE,
        region="NYISO",
        iso="NYISO",
        nerc_region="NPCC",
    )
    NYISO_ZONE_G = PowerNode(
        symbol="NYISO_G",
        name="NYISO Zone G (Hudson Valley)",
        location_type=LocationType.ZONE,
        region="NYISO",
        iso="NYISO",
        nerc_region="NPCC",
    )
    NYISO_ZONE_J = PowerNode(
        symbol="NYISO_J",
        name="NYISO Zone J (New York City)",
        location_type=LocationType.ZONE,
        region="NYISO",
        iso="NYISO",
        nerc_region="NPCC",
    )

    # -------------------------------------------------------------------
    # ISO New England
    # -------------------------------------------------------------------
    ISONE_MASS_HUB = PowerNode(
        symbol="ISONE_MH",
        name="ISO-NE Mass Hub (Internal Hub)",
        location_type=LocationType.HUB,
        region="ISO-NE",
        iso="ISO-NE",
        nerc_region="NPCC",
    )
    ISONE_CT = PowerNode(
        symbol="ISONE_CT",
        name="ISO-NE Connecticut Zone",
        location_type=LocationType.ZONE,
        region="ISO-NE",
        iso="ISO-NE",
        nerc_region="NPCC",
    )

    # -------------------------------------------------------------------
    # Midcontinent Independent System Operator
    # -------------------------------------------------------------------
    MISO_INDIANA = PowerNode(
        symbol="MISO_IN",
        name="MISO Indiana Hub",
        location_type=LocationType.HUB,
        region="MISO",
        iso="MISO",
        nerc_region="RFC",
    )
    MISO_LOUISIANA = PowerNode(
        symbol="MISO_LA",
        name="MISO Louisiana Hub",
        location_type=LocationType.HUB,
        region="MISO",
        iso="MISO",
        nerc_region="SERC",
    )

    # -------------------------------------------------------------------
    # Southwest Power Pool
    # -------------------------------------------------------------------
    SPP_SOUTH = PowerNode(
        symbol="SPP_S",
        name="SPP South Hub",
        location_type=LocationType.HUB,
        region="SPP",
        iso="SPP",
        nerc_region="SPP",
    )
    SPP_NORTH = PowerNode(
        symbol="SPP_N",
        name="SPP North Hub",
        location_type=LocationType.HUB,
        region="SPP",
        iso="SPP",
        nerc_region="SPP",
    )

    # -------------------------------------------------------------------
    # California Independent System Operator
    # -------------------------------------------------------------------
    CAISO_SP15 = PowerNode(
        symbol="SP15",
        name="CAISO SP15 (South of Path 15)",
        location_type=LocationType.HUB,
        region="CAISO",
        iso="CAISO",
        nerc_region="WECC",
    )
    CAISO_NP15 = PowerNode(
        symbol="NP15",
        name="CAISO NP15 (North of Path 15)",
        location_type=LocationType.HUB,
        region="CAISO",
        iso="CAISO",
        nerc_region="WECC",
    )
    CAISO_ZP26 = PowerNode(
        symbol="ZP26",
        name="CAISO ZP26 (Zone Path 26)",
        location_type=LocationType.HUB,
        region="CAISO",
        iso="CAISO",
        nerc_region="WECC",
    )

    # -------------------------------------------------------------------
    # Northwest (bilateral, no ISO)
    # -------------------------------------------------------------------
    MID_C = PowerNode(
        symbol="MID_C",
        name="Mid-Columbia",
        location_type=LocationType.HUB,
        region="Northwest",
        iso="",
        nerc_region="WECC",
    )
    PALO_VERDE = PowerNode(
        symbol="PV",
        name="Palo Verde",
        location_type=LocationType.HUB,
        region="Southwest",
        iso="",
        nerc_region="WECC",
    )


# ---------------------------------------------------------------------------
# ElectricPower — location- and profile-qualified product
# ---------------------------------------------------------------------------


@dataclass(frozen=True, kw_only=True)
class ElectricPower(Energy):
    """
    A location- and profile-qualified wholesale electricity product.

    Combines a power pricing node with a delivery profile to define
    a unique tradable product.

    :param location: The ISO/RTO pricing node or trading hub.
    :param delivery_profile: The delivery profile (Peak, Off-Peak, 7x24, etc.).
    """

    location: PowerNode
    delivery_profile: DeliveryProfile
    default_unit: Unit = U.MWh


# ---------------------------------------------------------------------------
# Helper to build symbol strings: "PWR_{node}_{profile}"
# ---------------------------------------------------------------------------


def _sym(node_symbol: str, profile_symbol: str) -> str:
    return f"PWR_{node_symbol}_{profile_symbol}"


def _name(node_name: str, profile_name: str) -> str:
    return f"{node_name} {profile_name}"


# Shortcuts for readability
_ATC = USDeliveryProfiles.ATC.value
_PEAK = USDeliveryProfiles.PEAK.value
_OFFPK = USDeliveryProfiles.OFF_PEAK.value


# ---------------------------------------------------------------------------
# US Power Assets — most-liquid location x profile combinations
# ---------------------------------------------------------------------------


class USPowerAssets(Enum):
    """
    Major US wholesale electricity products (most-liquid combinations).

    Naming convention: ``{ISO}_{NODE}_{PROFILE}``

    Only Around-the-Clock (7x24) and Peak (5x16) are defined per node
    since these are the primary traded products.  Off-Peak and Wrap
    products can be created at run time using :class:`ElectricPower`.
    """

    # ===================================================================
    # PJM
    # ===================================================================
    PJM_WEST_ATC = ElectricPower(
        symbol=_sym("PJM_WEST", "7x24"),
        name=_name("PJM Western Hub", "Around the Clock"),
        location=USPowerNodes.PJM_WEST.value,
        delivery_profile=_ATC,
    )
    PJM_WEST_PEAK = ElectricPower(
        symbol=_sym("PJM_WEST", "5x16"),
        name=_name("PJM Western Hub", "Peak (5x16)"),
        location=USPowerNodes.PJM_WEST.value,
        delivery_profile=_PEAK,
    )
    PJM_AD_ATC = ElectricPower(
        symbol=_sym("PJM_AD", "7x24"),
        name=_name("PJM AEP Dayton Hub", "Around the Clock"),
        location=USPowerNodes.PJM_AEP_DAYTON.value,
        delivery_profile=_ATC,
    )
    PJM_AD_PEAK = ElectricPower(
        symbol=_sym("PJM_AD", "5x16"),
        name=_name("PJM AEP Dayton Hub", "Peak (5x16)"),
        location=USPowerNodes.PJM_AEP_DAYTON.value,
        delivery_profile=_PEAK,
    )
    PJM_NI_ATC = ElectricPower(
        symbol=_sym("PJM_NI", "7x24"),
        name=_name("PJM NI Hub", "Around the Clock"),
        location=USPowerNodes.PJM_CHICAGO.value,
        delivery_profile=_ATC,
    )
    PJM_NI_PEAK = ElectricPower(
        symbol=_sym("PJM_NI", "5x16"),
        name=_name("PJM NI Hub", "Peak (5x16)"),
        location=USPowerNodes.PJM_CHICAGO.value,
        delivery_profile=_PEAK,
    )

    # ===================================================================
    # ERCOT
    # ===================================================================
    ERCOT_N_ATC = ElectricPower(
        symbol=_sym("ERCOT_N", "7x24"),
        name=_name("ERCOT North Hub", "Around the Clock"),
        location=USPowerNodes.ERCOT_NORTH.value,
        delivery_profile=_ATC,
    )
    ERCOT_N_PEAK = ElectricPower(
        symbol=_sym("ERCOT_N", "5x16"),
        name=_name("ERCOT North Hub", "Peak (5x16)"),
        location=USPowerNodes.ERCOT_NORTH.value,
        delivery_profile=_PEAK,
    )
    ERCOT_S_ATC = ElectricPower(
        symbol=_sym("ERCOT_S", "7x24"),
        name=_name("ERCOT South Hub", "Around the Clock"),
        location=USPowerNodes.ERCOT_SOUTH.value,
        delivery_profile=_ATC,
    )
    ERCOT_S_PEAK = ElectricPower(
        symbol=_sym("ERCOT_S", "5x16"),
        name=_name("ERCOT South Hub", "Peak (5x16)"),
        location=USPowerNodes.ERCOT_SOUTH.value,
        delivery_profile=_PEAK,
    )
    ERCOT_H_ATC = ElectricPower(
        symbol=_sym("ERCOT_H", "7x24"),
        name=_name("ERCOT Houston Hub", "Around the Clock"),
        location=USPowerNodes.ERCOT_HOUSTON.value,
        delivery_profile=_ATC,
    )
    ERCOT_H_PEAK = ElectricPower(
        symbol=_sym("ERCOT_H", "5x16"),
        name=_name("ERCOT Houston Hub", "Peak (5x16)"),
        location=USPowerNodes.ERCOT_HOUSTON.value,
        delivery_profile=_PEAK,
    )

    # ===================================================================
    # NYISO
    # ===================================================================
    NYISO_A_ATC = ElectricPower(
        symbol=_sym("NYISO_A", "7x24"),
        name=_name("NYISO Zone A", "Around the Clock"),
        location=USPowerNodes.NYISO_ZONE_A.value,
        delivery_profile=_ATC,
    )
    NYISO_J_ATC = ElectricPower(
        symbol=_sym("NYISO_J", "7x24"),
        name=_name("NYISO Zone J (NYC)", "Around the Clock"),
        location=USPowerNodes.NYISO_ZONE_J.value,
        delivery_profile=_ATC,
    )
    NYISO_J_PEAK = ElectricPower(
        symbol=_sym("NYISO_J", "5x16"),
        name=_name("NYISO Zone J (NYC)", "Peak (5x16)"),
        location=USPowerNodes.NYISO_ZONE_J.value,
        delivery_profile=_PEAK,
    )

    # ===================================================================
    # ISO-NE
    # ===================================================================
    ISONE_MH_ATC = ElectricPower(
        symbol=_sym("ISONE_MH", "7x24"),
        name=_name("ISO-NE Mass Hub", "Around the Clock"),
        location=USPowerNodes.ISONE_MASS_HUB.value,
        delivery_profile=_ATC,
    )
    ISONE_MH_PEAK = ElectricPower(
        symbol=_sym("ISONE_MH", "5x16"),
        name=_name("ISO-NE Mass Hub", "Peak (5x16)"),
        location=USPowerNodes.ISONE_MASS_HUB.value,
        delivery_profile=_PEAK,
    )

    # ===================================================================
    # MISO
    # ===================================================================
    MISO_IN_ATC = ElectricPower(
        symbol=_sym("MISO_IN", "7x24"),
        name=_name("MISO Indiana Hub", "Around the Clock"),
        location=USPowerNodes.MISO_INDIANA.value,
        delivery_profile=_ATC,
    )
    MISO_IN_PEAK = ElectricPower(
        symbol=_sym("MISO_IN", "5x16"),
        name=_name("MISO Indiana Hub", "Peak (5x16)"),
        location=USPowerNodes.MISO_INDIANA.value,
        delivery_profile=_PEAK,
    )

    # ===================================================================
    # SPP
    # ===================================================================
    SPP_S_ATC = ElectricPower(
        symbol=_sym("SPP_S", "7x24"),
        name=_name("SPP South Hub", "Around the Clock"),
        location=USPowerNodes.SPP_SOUTH.value,
        delivery_profile=_ATC,
    )
    SPP_S_PEAK = ElectricPower(
        symbol=_sym("SPP_S", "5x16"),
        name=_name("SPP South Hub", "Peak (5x16)"),
        location=USPowerNodes.SPP_SOUTH.value,
        delivery_profile=_PEAK,
    )

    # ===================================================================
    # CAISO
    # ===================================================================
    SP15_ATC = ElectricPower(
        symbol=_sym("SP15", "7x24"),
        name=_name("CAISO SP15", "Around the Clock"),
        location=USPowerNodes.CAISO_SP15.value,
        delivery_profile=_ATC,
    )
    SP15_PEAK = ElectricPower(
        symbol=_sym("SP15", "5x16"),
        name=_name("CAISO SP15", "Peak (5x16)"),
        location=USPowerNodes.CAISO_SP15.value,
        delivery_profile=_PEAK,
    )
    NP15_ATC = ElectricPower(
        symbol=_sym("NP15", "7x24"),
        name=_name("CAISO NP15", "Around the Clock"),
        location=USPowerNodes.CAISO_NP15.value,
        delivery_profile=_ATC,
    )
    NP15_PEAK = ElectricPower(
        symbol=_sym("NP15", "5x16"),
        name=_name("CAISO NP15", "Peak (5x16)"),
        location=USPowerNodes.CAISO_NP15.value,
        delivery_profile=_PEAK,
    )

    # ===================================================================
    # Bilateral (no ISO)
    # ===================================================================
    MID_C_ATC = ElectricPower(
        symbol=_sym("MID_C", "7x24"),
        name=_name("Mid-Columbia", "Around the Clock"),
        location=USPowerNodes.MID_C.value,
        delivery_profile=_ATC,
    )
    MID_C_PEAK = ElectricPower(
        symbol=_sym("MID_C", "5x16"),
        name=_name("Mid-Columbia", "Peak (5x16)"),
        location=USPowerNodes.MID_C.value,
        delivery_profile=_PEAK,
    )
    PV_ATC = ElectricPower(
        symbol=_sym("PV", "7x24"),
        name=_name("Palo Verde", "Around the Clock"),
        location=USPowerNodes.PALO_VERDE.value,
        delivery_profile=_ATC,
    )
    PV_PEAK = ElectricPower(
        symbol=_sym("PV", "5x16"),
        name=_name("Palo Verde", "Peak (5x16)"),
        location=USPowerNodes.PALO_VERDE.value,
        delivery_profile=_PEAK,
    )
