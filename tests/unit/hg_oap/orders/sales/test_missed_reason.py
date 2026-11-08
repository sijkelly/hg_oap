"""Tests for order missed reasons and outcome tracking."""

import pytest

from hg_oap.orders.sales.missed_reason import (
    OrderMissedReason,
    OrderOutcome,
    OrderOutcomeStatus,
)
from hg_oap.units.default_unit_system import U
from hg_oap.units.quantity import Quantity


# ---------------------------------------------------------------------------
# OrderMissedReason enum
# ---------------------------------------------------------------------------


def test_missed_reason_count():
    assert len(OrderMissedReason) == 10


@pytest.mark.parametrize(
    "member,value",
    [
        (OrderMissedReason.CLIENT_TRADED_AWAY, "Client traded away"),
        (OrderMissedReason.CLIENT_DECLINED, "Client decided not to execute"),
        (OrderMissedReason.TIME_EXPIRED, "Order time expired"),
        (OrderMissedReason.MARKET_TOO_FAR, "Market too far away"),
        (OrderMissedReason.CREDIT_LIMIT, "Credit limit reached"),
        (OrderMissedReason.INTERNAL_RISK_LIMIT, "Internal risk limit"),
        (OrderMissedReason.PRICE_DISAGREEMENT, "Price disagreement"),
        (OrderMissedReason.REGULATORY_RESTRICTION, "Regulatory restriction"),
        (OrderMissedReason.OPERATIONAL_ISSUE, "Operational issue"),
        (OrderMissedReason.OTHER, "Other"),
    ],
)
def test_missed_reason_values(member, value):
    assert member.value == value


# ---------------------------------------------------------------------------
# OrderOutcomeStatus enum
# ---------------------------------------------------------------------------


def test_outcome_status_count():
    assert len(OrderOutcomeStatus) == 4


@pytest.mark.parametrize(
    "member,value",
    [
        (OrderOutcomeStatus.FILLED, "Filled"),
        (OrderOutcomeStatus.PARTIALLY_FILLED, "PartiallyFilled"),
        (OrderOutcomeStatus.MISSED, "Missed"),
        (OrderOutcomeStatus.CANCELLED, "Cancelled"),
    ],
)
def test_outcome_status_values(member, value):
    assert member.value == value


# ---------------------------------------------------------------------------
# OrderOutcome
# ---------------------------------------------------------------------------


def test_outcome_filled():
    outcome = OrderOutcome(
        order_id="ORD-001",
        status=OrderOutcomeStatus.FILLED,
        filled_quantity=Quantity(qty=10000.0, unit=U.MMBtu),
        filled_price=3.50,
        filled_currency_symbol="USD",
        outcome_timestamp="2026-03-07T10:30:00Z",
    )
    assert outcome.order_id == "ORD-001"
    assert outcome.status == OrderOutcomeStatus.FILLED
    assert outcome.filled_quantity == Quantity(qty=10000.0, unit=U.MMBtu)
    assert outcome.filled_price == 3.50
    assert outcome.missed_reason is None
    assert outcome.missed_detail == ""


def test_outcome_missed_with_reason():
    outcome = OrderOutcome(
        order_id="ORD-002",
        status=OrderOutcomeStatus.MISSED,
        missed_reason=OrderMissedReason.CLIENT_TRADED_AWAY,
        missed_detail="Client went to competitor on price",
        outcome_timestamp="2026-03-07T11:00:00Z",
    )
    assert outcome.status == OrderOutcomeStatus.MISSED
    assert outcome.missed_reason == OrderMissedReason.CLIENT_TRADED_AWAY
    assert outcome.missed_detail == "Client went to competitor on price"
    assert outcome.filled_quantity is None
    assert outcome.filled_price is None


def test_outcome_partially_filled():
    outcome = OrderOutcome(
        order_id="ORD-003",
        status=OrderOutcomeStatus.PARTIALLY_FILLED,
        filled_quantity=Quantity(qty=5000.0, unit=U.kWh),
        filled_price=45.00,
        filled_currency_symbol="USD",
        missed_reason=OrderMissedReason.TIME_EXPIRED,
        missed_detail="Only 50% filled before expiry",
    )
    assert outcome.status == OrderOutcomeStatus.PARTIALLY_FILLED
    assert outcome.filled_quantity == Quantity(qty=5000.0, unit=U.kWh)
    assert outcome.missed_reason == OrderMissedReason.TIME_EXPIRED


def test_outcome_cancelled():
    outcome = OrderOutcome(
        order_id="ORD-004",
        status=OrderOutcomeStatus.CANCELLED,
        outcome_timestamp="2026-03-07T12:00:00Z",
    )
    assert outcome.status == OrderOutcomeStatus.CANCELLED
    assert outcome.missed_reason is None
    assert outcome.filled_quantity is None


def test_outcome_defaults():
    outcome = OrderOutcome(
        order_id="ORD-005",
        status=OrderOutcomeStatus.FILLED,
    )
    assert outcome.missed_reason is None
    assert outcome.missed_detail == ""
    assert outcome.filled_quantity is None
    assert outcome.filled_price is None
    assert outcome.filled_currency_symbol == ""
    assert outcome.outcome_timestamp == ""


def test_outcome_frozen():
    outcome = OrderOutcome(
        order_id="ORD-006",
        status=OrderOutcomeStatus.FILLED,
    )
    with pytest.raises(AttributeError):
        outcome.status = OrderOutcomeStatus.MISSED


def test_outcome_missed_market_too_far():
    outcome = OrderOutcome(
        order_id="ORD-007",
        status=OrderOutcomeStatus.MISSED,
        missed_reason=OrderMissedReason.MARKET_TOO_FAR,
        missed_detail="Bid was $0.15 away from offer",
    )
    assert outcome.missed_reason == OrderMissedReason.MARKET_TOO_FAR


def test_outcome_missed_credit_limit():
    outcome = OrderOutcome(
        order_id="ORD-008",
        status=OrderOutcomeStatus.MISSED,
        missed_reason=OrderMissedReason.CREDIT_LIMIT,
    )
    assert outcome.missed_reason == OrderMissedReason.CREDIT_LIMIT


def test_outcome_missed_regulatory():
    outcome = OrderOutcome(
        order_id="ORD-009",
        status=OrderOutcomeStatus.MISSED,
        missed_reason=OrderMissedReason.REGULATORY_RESTRICTION,
        missed_detail="Position limit exceeded",
    )
    assert outcome.missed_reason == OrderMissedReason.REGULATORY_RESTRICTION
    assert outcome.missed_detail == "Position limit exceeded"


@pytest.mark.parametrize(
    "reason",
    list(OrderMissedReason),
)
def test_outcome_accepts_all_missed_reasons(reason):
    outcome = OrderOutcome(
        order_id="ORD-PARAM",
        status=OrderOutcomeStatus.MISSED,
        missed_reason=reason,
    )
    assert outcome.missed_reason == reason
