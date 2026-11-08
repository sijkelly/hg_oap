"""
US natural gas definitions — hubs and location-qualified tradable products.

Defines the major pricing and delivery hubs used in the North American
natural gas market.  Each hub is associated with a primary interstate
pipeline and a US state.  Prices at these hubs are published daily by
exchanges (NYMEX/ICE) and price-reporting agencies (Platts, Argus).

In the North American gas market, "Natural Gas" alone is not a tradable
product.  A tradable product is defined by the combination of the base
commodity and a delivery location (hub).  For example, "Natural Gas at
Henry Hub" is the NYMEX benchmark, while "Natural Gas at Algonquin
Citygate" trades at a basis differential to Henry Hub.

Each :class:`NaturalGas` asset pairs the base Natural Gas commodity with
a specific :class:`~hg_oap.assets.location.GasHub`, producing a unique,
location-qualified product that can serve as the underlyer for
swaps, futures, forwards, and indices.
"""
from dataclasses import dataclass
from enum import Enum

from hg_oap.assets.location import GasHub, LocationType
from hg_oap.impl.assets.commodities import Energy
from hg_oap.units.default_unit_system import U
from hg_oap.units.unit import Unit

__all__ = (
    "NaturalGas",
    "USGasHubs",
    "USNaturalGasAssets",
)


# ---------------------------------------------------------------------------
# US Gas Hubs
# ---------------------------------------------------------------------------


class USGasHubs(Enum):
    """Major US natural gas pricing hubs."""

    # -----------------------------------------------------------------------
    # Gulf Coast / Louisiana
    # -----------------------------------------------------------------------
    HENRY_HUB = GasHub(
        symbol="HH",
        name="Henry Hub",
        location_type=LocationType.HUB,
        region="US Gulf Coast",
        pipeline="Sabine Pipe Line",
        state="LA",
    )

    # -----------------------------------------------------------------------
    # Northeast
    # -----------------------------------------------------------------------
    ALGONQUIN_CITYGATE = GasHub(
        symbol="AGT",
        name="Algonquin Citygate",
        location_type=LocationType.CITYGATE,
        region="US Northeast",
        pipeline="Algonquin Gas Transmission",
        state="MA",
    )
    TRANSCO_Z6_NY = GasHub(
        symbol="TZ6NY",
        name="Transco Zone 6 NY",
        location_type=LocationType.ZONE,
        region="US Northeast",
        pipeline="Transcontinental Gas Pipe Line",
        state="NY",
    )
    IROQUOIS_Z2 = GasHub(
        symbol="IGT_Z2",
        name="Iroquois Zone 2",
        location_type=LocationType.ZONE,
        region="US Northeast",
        pipeline="Iroquois Gas Transmission",
        state="CT",
    )
    TETCO_M3 = GasHub(
        symbol="TETCO_M3",
        name="TETCO M-3",
        location_type=LocationType.ZONE,
        region="US Northeast",
        pipeline="Texas Eastern Transmission",
        state="PA",
    )

    # -----------------------------------------------------------------------
    # Mid-Continent / Appalachia
    # -----------------------------------------------------------------------
    DOMINION_SOUTH = GasHub(
        symbol="DOM_S",
        name="Dominion South",
        location_type=LocationType.HUB,
        region="US Appalachia",
        pipeline="Dominion Transmission",
        state="PA",
    )
    COLUMBIA_GULF_MAINLINE = GasHub(
        symbol="TCO",
        name="Columbia Gulf Mainline",
        location_type=LocationType.HUB,
        region="US Appalachia",
        pipeline="Columbia Gulf Transmission",
        state="KY",
    )

    # -----------------------------------------------------------------------
    # Midwest
    # -----------------------------------------------------------------------
    CHICAGO_CITYGATE = GasHub(
        symbol="CGT",
        name="Chicago Citygate",
        location_type=LocationType.CITYGATE,
        region="US Midwest",
        pipeline="Natural Gas Pipeline of America",
        state="IL",
    )
    DAWN = GasHub(
        symbol="DAWN",
        name="Dawn (Ontario)",
        location_type=LocationType.HUB,
        region="US/Canada Border",
        pipeline="Union Gas",
        state="ON",
    )

    # -----------------------------------------------------------------------
    # West Texas / Permian
    # -----------------------------------------------------------------------
    WAHA = GasHub(
        symbol="WAHA",
        name="Waha Hub",
        location_type=LocationType.HUB,
        region="US Permian Basin",
        pipeline="El Paso Natural Gas",
        state="TX",
    )

    # -----------------------------------------------------------------------
    # West Coast
    # -----------------------------------------------------------------------
    SOCAL_CITYGATE = GasHub(
        symbol="SCG",
        name="SoCal Citygate",
        location_type=LocationType.CITYGATE,
        region="US West Coast",
        pipeline="SoCal Gas",
        state="CA",
    )
    PG_AND_E_CITYGATE = GasHub(
        symbol="PGE",
        name="PG&E Citygate",
        location_type=LocationType.CITYGATE,
        region="US West Coast",
        pipeline="Pacific Gas & Electric",
        state="CA",
    )

    # -----------------------------------------------------------------------
    # Rockies
    # -----------------------------------------------------------------------
    OPAL = GasHub(
        symbol="OPAL",
        name="Opal Hub",
        location_type=LocationType.HUB,
        region="US Rockies",
        pipeline="Kern River Gas Transmission",
        state="WY",
    )

    # -----------------------------------------------------------------------
    # Southeast
    # -----------------------------------------------------------------------
    TRANSCO_Z4 = GasHub(
        symbol="TZ4",
        name="Transco Zone 4",
        location_type=LocationType.ZONE,
        region="US Southeast",
        pipeline="Transcontinental Gas Pipe Line",
        state="GA",
    )
    FGT_Z3 = GasHub(
        symbol="FGT_Z3",
        name="Florida Gas Transmission Zone 3",
        location_type=LocationType.ZONE,
        region="US Southeast",
        pipeline="Florida Gas Transmission",
        state="FL",
    )


# ---------------------------------------------------------------------------
# NaturalGas — location-qualified gas product
# ---------------------------------------------------------------------------


@dataclass(frozen=True, kw_only=True)
class NaturalGas(Energy):
    """
    A location-qualified natural gas product.

    Combines the base Natural Gas commodity with a specific delivery
    hub to define a unique tradable product.

    :param location: The gas hub where this product is priced/delivered.
    """

    location: GasHub
    default_unit: Unit = U.MMBtu


# ---------------------------------------------------------------------------
# US Natural Gas Assets — most-liquid hub products
# ---------------------------------------------------------------------------


class USNaturalGasAssets(Enum):
    """
    Major US natural gas products, each defined by a delivery hub.

    These assets serve as underlyers for NYMEX/ICE futures, OTC swaps,
    basis swaps, and published price indices.
    """

    # -------------------------------------------------------------------
    # Gulf Coast — Benchmark
    # -------------------------------------------------------------------
    NG_HENRY_HUB = NaturalGas(
        symbol="NG_HH",
        name="Natural Gas Henry Hub",
        location=USGasHubs.HENRY_HUB.value,
    )

    # -------------------------------------------------------------------
    # Northeast
    # -------------------------------------------------------------------
    NG_ALGONQUIN = NaturalGas(
        symbol="NG_AGT",
        name="Natural Gas Algonquin Citygate",
        location=USGasHubs.ALGONQUIN_CITYGATE.value,
    )
    NG_TRANSCO_Z6_NY = NaturalGas(
        symbol="NG_TZ6NY",
        name="Natural Gas Transco Z6 NY",
        location=USGasHubs.TRANSCO_Z6_NY.value,
    )
    NG_IROQUOIS_Z2 = NaturalGas(
        symbol="NG_IGT_Z2",
        name="Natural Gas Iroquois Zone 2",
        location=USGasHubs.IROQUOIS_Z2.value,
    )
    NG_TETCO_M3 = NaturalGas(
        symbol="NG_TETCO_M3",
        name="Natural Gas TETCO M-3",
        location=USGasHubs.TETCO_M3.value,
    )

    # -------------------------------------------------------------------
    # Appalachia
    # -------------------------------------------------------------------
    NG_DOMINION_SOUTH = NaturalGas(
        symbol="NG_DOM_S",
        name="Natural Gas Dominion South",
        location=USGasHubs.DOMINION_SOUTH.value,
    )
    NG_COLUMBIA_GULF = NaturalGas(
        symbol="NG_TCO",
        name="Natural Gas Columbia Gulf Mainline",
        location=USGasHubs.COLUMBIA_GULF_MAINLINE.value,
    )

    # -------------------------------------------------------------------
    # Midwest
    # -------------------------------------------------------------------
    NG_CHICAGO = NaturalGas(
        symbol="NG_CGT",
        name="Natural Gas Chicago Citygate",
        location=USGasHubs.CHICAGO_CITYGATE.value,
    )
    NG_DAWN = NaturalGas(
        symbol="NG_DAWN",
        name="Natural Gas Dawn",
        location=USGasHubs.DAWN.value,
    )

    # -------------------------------------------------------------------
    # Permian / West Texas
    # -------------------------------------------------------------------
    NG_WAHA = NaturalGas(
        symbol="NG_WAHA",
        name="Natural Gas Waha",
        location=USGasHubs.WAHA.value,
    )

    # -------------------------------------------------------------------
    # West Coast
    # -------------------------------------------------------------------
    NG_SOCAL = NaturalGas(
        symbol="NG_SCG",
        name="Natural Gas SoCal Citygate",
        location=USGasHubs.SOCAL_CITYGATE.value,
    )
    NG_PGE = NaturalGas(
        symbol="NG_PGE",
        name="Natural Gas PG&E Citygate",
        location=USGasHubs.PG_AND_E_CITYGATE.value,
    )

    # -------------------------------------------------------------------
    # Rockies
    # -------------------------------------------------------------------
    NG_OPAL = NaturalGas(
        symbol="NG_OPAL",
        name="Natural Gas Opal",
        location=USGasHubs.OPAL.value,
    )

    # -------------------------------------------------------------------
    # Southeast
    # -------------------------------------------------------------------
    NG_TRANSCO_Z4 = NaturalGas(
        symbol="NG_TZ4",
        name="Natural Gas Transco Zone 4",
        location=USGasHubs.TRANSCO_Z4.value,
    )
    NG_FGT_Z3 = NaturalGas(
        symbol="NG_FGT_Z3",
        name="Natural Gas FGT Zone 3",
        location=USGasHubs.FGT_Z3.value,
    )
