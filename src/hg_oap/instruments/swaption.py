"""
Swaption instrument type — an option granting the right to enter a swap.

Swaptions are commonly used in commodity markets for managing optionality
on forward price exposure. In US power and gas markets, daily-exercise
swaptions are used for swing and storage optimisation.
"""
from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Optional

from hg_oap.instruments.instrument import Instrument
from hg_oap.instruments.swap import Swap
from hg_oap.units.quantity import Quantity
from hg_oap.units.unit import Unit
from hg_oap.utils import SELF

__all__ = (
    "ExerciseStyle",
    "OptionType",
    "Swaption",
)


class ExerciseStyle(Enum):
    """Exercise style of the swaption."""

    EUROPEAN = "European"
    AMERICAN = "American"
    BERMUDAN = "Bermudan"


class OptionType(Enum):
    """Whether the swaption holder has the right to pay or receive fixed."""

    PAYER = "Payer"
    RECEIVER = "Receiver"


@dataclass(frozen=True, kw_only=True)
class Swaption(Instrument):
    """
    An option granting the holder the right, but not the obligation,
    to enter into an underlying swap at a predetermined strike price.

    In commodity markets:

    - A **payer swaption** gives the right to pay fixed / receive floating
      (equivalent to a call on the commodity price).
    - A **receiver swaption** gives the right to receive fixed / pay floating
      (equivalent to a put on the commodity price).

    :param underlying: The swap that the holder may enter upon exercise.
    :param option_type: Payer (right to pay fixed) or Receiver (right to receive fixed).
    :param exercise_style: European, American, or Bermudan exercise.
    :param expiry_date: The last date on which the option may be exercised.
    :param strike_price: The fixed price at which the holder may enter the swap.
        If *None*, the strike is the fixed price already defined on the
        underlying swap's fixed leg.
    :param premium: The upfront premium paid for the swaption.
    """

    SELF: "Swaption" = SELF

    underlying: Swap
    option_type: OptionType
    exercise_style: ExerciseStyle = ExerciseStyle.EUROPEAN
    expiry_date: date = SELF.underlying.effective_date
    strike_price: Optional[Quantity] = None
    premium: Optional[Quantity] = None

    currency_unit: Unit = SELF.underlying.currency_unit
    unit: Unit = SELF.underlying.unit
    unit_conversion_factors: tuple[Quantity, ...] = ()
