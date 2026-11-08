"""
Order lifecycle event model for data lake analytics.

Captures every state transition of a sales order so that downstream
analytics can answer: *what is ordered, what is missed, and what is
executing*.  Each :class:`OrderLifecycleEvent` is a self-contained
record suitable for ingestion into a data lake or event store.
"""

from dataclasses import dataclass
from enum import Enum

from hgraph import CompoundScalar

__all__ = (
    "OrderLifecycleState",
    "OrderLifecycleEvent",
)


class OrderLifecycleState(Enum):
    """States tracked for data lake analytics.

    These states form the superset of transitions that a sales order
    can pass through from reception to completion.
    """

    RECEIVED = "Received"
    ACKNOWLEDGED = "Acknowledged"
    WORKING = "Working"
    PARTIALLY_FILLED = "PartiallyFilled"
    FILLED = "Filled"
    MISSED = "Missed"
    CANCELLED = "Cancelled"
    EXPIRED = "Expired"


@dataclass(frozen=True, kw_only=True)
class OrderLifecycleEvent(CompoundScalar):
    """A single lifecycle event for data lake consumption.

    Each instance captures one state transition together with a
    denormalised snapshot of the key order attributes at that point
    in time.

    :param event_id: Unique event identifier.
    :param order_id: The order this event belongs to.
    :param timestamp: ISO 8601 timestamp of the event.
    :param state: The lifecycle state the order transitioned to.
    :param salesperson_id: Identifier of the responsible salesperson.
    :param desk: Trading desk identifier.
    :param instrument_category: Instrument family (e.g. ``"FixedFloatSwap"``).
    :param underlying_asset: Underlying asset symbol.
    :param counterparty: Counterparty identifier.
    :param notional_qty: Notional quantity value.
    :param notional_unit: Quantity unit string (e.g. ``"MMBtu"``).
    :param price: Order price value.
    :param price_currency: Currency of the price.
    :param ev_amount: Computed Expected Value (commission).
    :param ev_currency: Currency of the EV amount.
    :param missed_reason: Standardised missed reason (when state is MISSED).
    :param missed_detail: Free-text detail for missed orders.
    :param notes: Additional notes.
    """

    event_id: str
    order_id: str
    timestamp: str
    state: OrderLifecycleState
    salesperson_id: str = ""
    desk: str = ""
    instrument_category: str = ""
    underlying_asset: str = ""
    counterparty: str = ""
    notional_qty: float = 0.0
    notional_unit: str = ""
    price: float = 0.0
    price_currency: str = ""
    ev_amount: float = 0.0
    ev_currency: str = ""
    missed_reason: str = ""
    missed_detail: str = ""
    notes: str = ""
