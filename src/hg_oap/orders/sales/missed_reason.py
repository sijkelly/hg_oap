"""
Order missed reasons and outcome tracking for sales analytics.

Provides an enumeration of standard reasons why a sales order was
not executed, and an :class:`OrderOutcome` dataclass that captures
the final disposition of every order (filled, missed, cancelled, etc.).
"""

from dataclasses import dataclass
from enum import Enum

from hgraph import CompoundScalar

from hg_oap.units.quantity import Quantity

__all__ = (
    "OrderMissedReason",
    "OrderOutcomeStatus",
    "OrderOutcome",
)


class OrderMissedReason(Enum):
    """Standard reasons a sales order was missed or not executed.

    Sales personnel select one of these when recording why an order
    did not result in a trade.
    """

    CLIENT_TRADED_AWAY = "Client traded away"
    CLIENT_DECLINED = "Client decided not to execute"
    TIME_EXPIRED = "Order time expired"
    MARKET_TOO_FAR = "Market too far away"
    CREDIT_LIMIT = "Credit limit reached"
    INTERNAL_RISK_LIMIT = "Internal risk limit"
    PRICE_DISAGREEMENT = "Price disagreement"
    REGULATORY_RESTRICTION = "Regulatory restriction"
    OPERATIONAL_ISSUE = "Operational issue"
    OTHER = "Other"


class OrderOutcomeStatus(Enum):
    """High-level outcome status for a sales order."""

    FILLED = "Filled"
    PARTIALLY_FILLED = "PartiallyFilled"
    MISSED = "Missed"
    CANCELLED = "Cancelled"


@dataclass(frozen=True, kw_only=True)
class OrderOutcome(CompoundScalar):
    """Captures the final outcome of a sales order.

    For filled orders, *filled_quantity* and *filled_price* record the
    execution details.  For missed orders, *missed_reason* and
    *missed_detail* explain why the order was not filled.

    :param order_id: The order this outcome applies to.
    :param status: High-level outcome status.
    :param missed_reason: Standardised reason (required when *status* is MISSED).
    :param missed_detail: Free-text detail from the salesperson.
    :param filled_quantity: Quantity that was filled (for FILLED / PARTIALLY_FILLED).
    :param filled_price: Execution price per unit (for FILLED / PARTIALLY_FILLED).
    :param filled_currency_symbol: Currency of the filled price.
    :param outcome_timestamp: ISO 8601 timestamp of the outcome event.
    """

    order_id: str
    status: OrderOutcomeStatus
    missed_reason: OrderMissedReason | None = None
    missed_detail: str = ""
    filled_quantity: Quantity | None = None
    filled_price: float | None = None
    filled_currency_symbol: str = ""
    outcome_timestamp: str = ""
