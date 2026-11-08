"""
Location and delivery point abstractions for commodity trading.

Provides the foundational types for representing physical delivery
locations where commodities are priced and/or delivered. In energy
markets, location is the primary differentiator between otherwise
identical commodity products — Natural Gas at Henry Hub is a
different product from Natural Gas at Algonquin Citygate.
"""
from dataclasses import dataclass
from enum import Enum
from typing import Optional

from hg_oap.units.default_unit_system import U
from hg_oap.units.unit import Unit
from hg_oap.utils.exprclass import ExprClass
from hgraph import CompoundScalar

__all__ = (
    "Location",
    "LocationType",
    "GasHub",
    "PowerNode",
    "DeliveryProfile",
    "DeliveryType",
)


class LocationType(Enum):
    """Classification of a delivery or pricing location."""

    HUB = "Hub"
    ZONE = "Zone"
    NODE = "Node"
    CITYGATE = "Citygate"
    POOL = "Pool"
    INTERCONNECT = "Interconnect"
    BORDER = "Border"


class DeliveryType(Enum):
    """Standard power delivery profile types based on NERC definitions."""

    AROUND_THE_CLOCK = "7x24"
    ON_PEAK = "Peak"
    OFF_PEAK = "Off-Peak"
    ON_PEAK_WEEKDAY = "5x16"
    WRAP = "Wrap"
    CUSTOM = "Custom"


@dataclass(frozen=True, kw_only=True)
class Location(CompoundScalar, ExprClass):
    """
    A physical or notional location at which a commodity is priced
    or delivered.

    Locations are not tradable instruments or holdable assets.
    They serve as qualifiers that, combined with a commodity and
    a delivery period, define a unique product.

    :param symbol: Short identifier (e.g. ``"HH"``, ``"PJM_WEST"``).
    :param name: Human-readable name.
    :param location_type: Classification of the location.
    :param region: Geographic region or market area (e.g. ``"US"``, ``"ERCOT"``).
    :param default_unit: Default pricing/quantity unit at this location.
    """

    symbol: str
    name: str
    location_type: LocationType
    region: Optional[str] = None
    default_unit: Unit = U.NONE


@dataclass(frozen=True, kw_only=True)
class GasHub(Location):
    """
    A natural gas pricing or delivery hub.

    Gas hubs are the primary pricing points in the North American
    natural gas market.  Each hub is associated with one or more
    interstate pipelines and is identified by a state or region.

    :param pipeline: Primary interstate pipeline serving this hub.
    :param state: US state code where the hub is located (e.g. ``"LA"``, ``"MA"``).
    """

    pipeline: Optional[str] = None
    state: Optional[str] = None
    default_unit: Unit = U.MMBtu


@dataclass(frozen=True, kw_only=True)
class PowerNode(Location):
    """
    A power market pricing node or zone.

    Power nodes are defined by Independent System Operators (ISOs)
    and Regional Transmission Organisations (RTOs).  They represent
    either a specific generation/load bus or an aggregated trading
    hub within the ISO's footprint.

    :param iso: ISO/RTO identifier (e.g. ``"PJM"``, ``"ERCOT"``, ``"NYISO"``).
    :param nerc_region: NERC reliability region (e.g. ``"RFC"``, ``"TRE"``, ``"NPCC"``).
    """

    iso: str = ""
    nerc_region: Optional[str] = None
    default_unit: Unit = U.MWh


@dataclass(frozen=True, kw_only=True)
class DeliveryProfile(CompoundScalar, ExprClass):
    """
    Defines *when* power is delivered within a delivery period.

    Power is unique among commodities in that the *time of delivery*
    materially affects the price.  A delivery profile specifies the
    hours and days during which power flows.

    Standard NERC-based profiles:

    - **7x24** (Around-the-Clock): all 24 hours, 7 days a week.
    - **Peak** (5x16): hours ending 07–22 (6 AM–10 PM), Mon–Fri,
      excluding NERC holidays.
    - **Off-Peak**: all hours *not* in the Peak window.
    - **Wrap** (2x16 + 7x8): Off-Peak weekday hours plus all
      weekend hours.

    :param symbol: Short identifier (e.g. ``"5x16"``, ``"7x24"``).
    :param name: Human-readable name.
    :param delivery_type: Standard delivery type classification.
    :param hours: Tuple of hours-ending included in this profile
        (1-indexed, 1 = midnight–1 AM, … 24 = 11 PM–midnight).
        ``()`` means all hours.
    :param weekdays: Tuple of ISO weekday numbers included
        (1 = Monday … 7 = Sunday).  ``()`` means all days.
    :param exclude_nerc_holidays: Whether NERC holidays are
        excluded from this profile (standard for Peak).
    """

    symbol: str
    name: str
    delivery_type: DeliveryType
    hours: tuple[int, ...] = ()
    weekdays: tuple[int, ...] = ()
    exclude_nerc_holidays: bool = False
