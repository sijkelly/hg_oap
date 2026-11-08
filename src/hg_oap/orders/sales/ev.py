"""
Expected Value (EV) rate and calculation model for sales economics.

Defines the rate configuration that determines the sales commission
(EV) for each instrument category and quantity unit, and provides
a pure-function calculator that produces an :class:`EVCalculation`
from an order's quantity and the applicable rate.
"""

from dataclasses import dataclass
from datetime import date
from enum import Enum

from hgraph import CompoundScalar

from hg_oap.units.quantity import Quantity
from hg_oap.units.unit import Unit

__all__ = (
    "InstrumentCategory",
    "EVRate",
    "EVCalculation",
    "calculate_ev",
)


class InstrumentCategory(Enum):
    """Broad instrument categories for EV rate lookup.

    Each value maps to a family of instruments that share a common
    commission schedule.
    """

    FIXED_FLOAT_SWAP = "FixedFloatSwap"
    BASIS_SWAP = "BasisSwap"
    SWAPTION = "Swaption"
    FORWARD = "Forward"
    FUTURE = "Future"
    OPTION = "Option"


@dataclass(frozen=True, kw_only=True)
class EVRate(CompoundScalar):
    """Expected-value rate configuration for an instrument category and unit.

    The *rate_per_unit* is a percentage expressed as a decimal
    (e.g. ``0.02`` means 2 %).  It is applied to the order quantity
    to produce the EV amount:

        ev_amount = quantity.qty * rate_per_unit

    :param instrument_category: The instrument family this rate covers.
    :param unit: The quantity unit this rate applies to (e.g. ``U.MMBtu``).
    :param rate_per_unit: Percentage expressed as a decimal.
    :param currency_symbol: Currency the resulting EV is denominated in.
    :param effective_date: When this rate becomes effective (``None`` = always).
    :param expiry_date: When this rate expires (``None`` = no expiry).
    """

    instrument_category: InstrumentCategory
    unit: Unit
    rate_per_unit: float
    currency_symbol: str = "USD"
    effective_date: date | None = None
    expiry_date: date | None = None


@dataclass(frozen=True, kw_only=True)
class EVCalculation(CompoundScalar):
    """Result of computing the EV for a specific order or trade.

    :param order_id: The order identifier the calculation applies to.
    :param instrument_category: Category used for rate lookup.
    :param ev_rate: The rate record that was applied.
    :param quantity: The order notional quantity.
    :param ev_amount: Computed commission: ``quantity.qty * ev_rate.rate_per_unit``.
    :param ev_currency_symbol: Currency of *ev_amount*.
    """

    order_id: str
    instrument_category: InstrumentCategory
    ev_rate: EVRate
    quantity: Quantity
    ev_amount: float
    ev_currency_symbol: str


def calculate_ev(
    order_id: str,
    instrument_category: InstrumentCategory,
    quantity: Quantity,
    ev_rate: EVRate,
) -> EVCalculation:
    """Compute the Expected Value (commission) for an order.

    :param order_id: Unique order identifier.
    :param instrument_category: Instrument family for the order.
    :param quantity: Notional quantity of the order.
    :param ev_rate: The applicable EV rate record.
    :returns: An :class:`EVCalculation` with the computed *ev_amount*.
    :raises ValueError: If *ev_rate.instrument_category* does not match
        *instrument_category*, or if the rate unit does not match the
        quantity unit.
    """
    if ev_rate.instrument_category != instrument_category:
        raise ValueError(
            f"EV rate instrument category {ev_rate.instrument_category.value} "
            f"does not match order instrument category {instrument_category.value}"
        )
    if ev_rate.unit != quantity.unit:
        raise ValueError(
            f"EV rate unit {ev_rate.unit} does not match quantity unit {quantity.unit}"
        )

    ev_amount = quantity.qty * ev_rate.rate_per_unit

    return EVCalculation(
        order_id=order_id,
        instrument_category=instrument_category,
        ev_rate=ev_rate,
        quantity=quantity,
        ev_amount=ev_amount,
        ev_currency_symbol=ev_rate.currency_symbol,
    )
