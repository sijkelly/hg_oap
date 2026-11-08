"""
Swap instrument types for OTC commodity and financial swaps.

Provides the foundational swap leg and swap instrument abstractions
used in commodity markets, including fixed-float and basis (float-float)
swaps commonly traded by swap dealers in US power and gas markets.
"""
from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Optional

from hg_oap.assets.currency import Currency
from hg_oap.dates.tenor import Tenor
from hg_oap.instruments.index import Index
from hg_oap.instruments.instrument import Instrument
from hg_oap.units.quantity import Quantity
from hg_oap.units.unit import Unit
from hg_oap.utils import SELF
from hgraph import CompoundScalar

from hg_oap.utils.exprclass import ExprClass

__all__ = (
    "PaymentFrequency",
    "SwapSettlementMethod",
    "SwapLeg",
    "FixedLeg",
    "FloatingLeg",
    "Swap",
    "FixedFloatSwap",
    "BasisSwap",
)


class PaymentFrequency(Enum):
    """Standard payment/settlement frequencies for swap contracts."""

    DAILY = "Daily"
    WEEKLY = "Weekly"
    MONTHLY = "Monthly"
    QUARTERLY = "Quarterly"
    SEMI_ANNUAL = "Semi-Annual"
    ANNUAL = "Annual"


class SwapSettlementMethod(Enum):
    """Settlement method for swap contracts."""

    FINANCIAL = "Financial"
    PHYSICAL = "Physical"


@dataclass(frozen=True, kw_only=True)
class SwapLeg(CompoundScalar, ExprClass):
    """
    A single leg of a swap contract.

    :param notional_quantity: The notional quantity for this leg (e.g. 10000 MMBtu/month).
    :param currency: The settlement currency for cash flows on this leg.
    :param payment_frequency: How often this leg settles.
    """

    notional_quantity: Quantity
    currency: Currency
    payment_frequency: PaymentFrequency = PaymentFrequency.MONTHLY


@dataclass(frozen=True, kw_only=True)
class FixedLeg(SwapLeg):
    """
    A fixed-price leg of a swap contract.

    The payer of a fixed leg pays a predetermined price per unit of the
    notional quantity for each settlement period.

    :param fixed_price: The fixed price per unit (e.g. 3.50 USD/MMBtu).
    """

    fixed_price: Quantity


@dataclass(frozen=True, kw_only=True)
class FloatingLeg(SwapLeg):
    """
    A floating-price leg of a swap contract.

    The payer of a floating leg pays a price determined by an index
    reference, plus an optional spread.

    :param index: The reference index for price determination (e.g. Henry Hub LD1).
    :param spread: An optional fixed spread added to the index price.
    """

    index: Index
    spread: Optional[Quantity] = None


@dataclass(frozen=True, kw_only=True)
class Swap(Instrument):
    """
    Base class for OTC swap instruments.

    A swap is an agreement to exchange cash flows between two legs over
    a defined period. In commodity markets, swaps typically reference
    a notional quantity of a physical commodity and settle financially
    against a published price index.

    :param pay_leg: The leg the holder pays on.
    :param receive_leg: The leg the holder receives on.
    :param effective_date: The start date of the swap.
    :param termination_date: The end date of the swap.
    :param settlement_method: Financial (cash) or physical settlement.
    """

    SELF: "Swap" = SELF

    pay_leg: SwapLeg
    receive_leg: SwapLeg
    effective_date: date
    termination_date: date
    settlement_method: SwapSettlementMethod = SwapSettlementMethod.FINANCIAL

    currency_unit: Unit = SELF.pay_leg.currency.unit
    unit: Unit = SELF.pay_leg.notional_quantity.unit
    unit_conversion_factors: tuple[Quantity, ...] = ()

    tenor: str = lambda self: str(Tenor(y=0, m=_month_diff(self.effective_date, self.termination_date)))


@dataclass(frozen=True, kw_only=True)
class FixedFloatSwap(Swap):
    """
    A fixed-for-floating commodity swap.

    One party pays a fixed price and receives a floating price determined
    by a reference index, or vice versa. This is the most common OTC
    commodity derivative — the standard product for a swap dealer in
    US power and gas markets.

    Example: Pay fixed 3.50 USD/MMBtu, receive NYMEX Henry Hub LD1 monthly
    settlement for 10,000 MMBtu/month over calendar year 2026.

    :param fixed_leg: The fixed-price leg of the swap.
    :param floating_leg: The floating-price leg of the swap.
    """

    SELF: "FixedFloatSwap" = SELF

    fixed_leg: FixedLeg
    floating_leg: FloatingLeg

    pay_leg: SwapLeg = SELF.fixed_leg
    receive_leg: SwapLeg = SELF.floating_leg


@dataclass(frozen=True, kw_only=True)
class BasisSwap(Swap):
    """
    A floating-for-floating (basis) commodity swap.

    Both legs reference different floating indices, typically at different
    delivery locations. Used to hedge or speculate on the price differential
    between two locations or products.

    Example: Pay Algonquin Citygate index, receive Henry Hub index for
    10,000 MMBtu/month — hedging the New England basis differential.

    :param leg_a: The first floating leg.
    :param leg_b: The second floating leg.
    """

    SELF: "BasisSwap" = SELF

    leg_a: FloatingLeg
    leg_b: FloatingLeg

    pay_leg: SwapLeg = SELF.leg_a
    receive_leg: SwapLeg = SELF.leg_b


def _month_diff(start: date, end: date) -> int:
    """
    Calculate the number of months between two dates.

    :param start: The start date.
    :param end: The end date.
    :returns: The number of whole months from start to end.
    """
    return (end.year - start.year) * 12 + (end.month - start.month)
