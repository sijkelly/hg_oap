"""Tests for order lifecycle event model."""

import pytest

from hg_oap.orders.sales.lifecycle import (
    OrderLifecycleEvent,
    OrderLifecycleState,
)


# ---------------------------------------------------------------------------
# OrderLifecycleState enum
# ---------------------------------------------------------------------------


def test_lifecycle_state_count():
    assert len(OrderLifecycleState) == 8


@pytest.mark.parametrize(
    "member,value",
    [
        (OrderLifecycleState.RECEIVED, "Received"),
        (OrderLifecycleState.ACKNOWLEDGED, "Acknowledged"),
        (OrderLifecycleState.WORKING, "Working"),
        (OrderLifecycleState.PARTIALLY_FILLED, "PartiallyFilled"),
        (OrderLifecycleState.FILLED, "Filled"),
        (OrderLifecycleState.MISSED, "Missed"),
        (OrderLifecycleState.CANCELLED, "Cancelled"),
        (OrderLifecycleState.EXPIRED, "Expired"),
    ],
)
def test_lifecycle_state_values(member, value):
    assert member.value == value


# ---------------------------------------------------------------------------
# OrderLifecycleEvent
# ---------------------------------------------------------------------------


def test_lifecycle_event_creation():
    event = OrderLifecycleEvent(
        event_id="EVT-001",
        order_id="ORD-001",
        timestamp="2026-03-07T09:00:00Z",
        state=OrderLifecycleState.RECEIVED,
        salesperson_id="SP-100",
        desk="Power-East",
        instrument_category="FixedFloatSwap",
        underlying_asset="PJM-WEST",
        counterparty="ACME-ENERGY",
        notional_qty=10000.0,
        notional_unit="MWh",
        price=45.50,
        price_currency="USD",
        ev_amount=200.0,
        ev_currency="USD",
    )
    assert event.event_id == "EVT-001"
    assert event.order_id == "ORD-001"
    assert event.timestamp == "2026-03-07T09:00:00Z"
    assert event.state == OrderLifecycleState.RECEIVED
    assert event.salesperson_id == "SP-100"
    assert event.desk == "Power-East"
    assert event.instrument_category == "FixedFloatSwap"
    assert event.underlying_asset == "PJM-WEST"
    assert event.counterparty == "ACME-ENERGY"
    assert event.notional_qty == 10000.0
    assert event.notional_unit == "MWh"
    assert event.price == 45.50
    assert event.price_currency == "USD"
    assert event.ev_amount == 200.0
    assert event.ev_currency == "USD"


def test_lifecycle_event_defaults():
    event = OrderLifecycleEvent(
        event_id="EVT-002",
        order_id="ORD-002",
        timestamp="2026-03-07T10:00:00Z",
        state=OrderLifecycleState.WORKING,
    )
    assert event.salesperson_id == ""
    assert event.desk == ""
    assert event.instrument_category == ""
    assert event.underlying_asset == ""
    assert event.counterparty == ""
    assert event.notional_qty == 0.0
    assert event.notional_unit == ""
    assert event.price == 0.0
    assert event.price_currency == ""
    assert event.ev_amount == 0.0
    assert event.ev_currency == ""
    assert event.missed_reason == ""
    assert event.missed_detail == ""
    assert event.notes == ""


def test_lifecycle_event_frozen():
    event = OrderLifecycleEvent(
        event_id="EVT-003",
        order_id="ORD-003",
        timestamp="2026-03-07T11:00:00Z",
        state=OrderLifecycleState.FILLED,
    )
    with pytest.raises(AttributeError):
        event.state = OrderLifecycleState.MISSED


def test_lifecycle_event_missed_with_reason():
    event = OrderLifecycleEvent(
        event_id="EVT-004",
        order_id="ORD-004",
        timestamp="2026-03-07T12:00:00Z",
        state=OrderLifecycleState.MISSED,
        missed_reason="Client traded away",
        missed_detail="Client went to competitor for better price",
    )
    assert event.state == OrderLifecycleState.MISSED
    assert event.missed_reason == "Client traded away"
    assert event.missed_detail == "Client went to competitor for better price"


def test_lifecycle_event_with_notes():
    event = OrderLifecycleEvent(
        event_id="EVT-005",
        order_id="ORD-005",
        timestamp="2026-03-07T13:00:00Z",
        state=OrderLifecycleState.ACKNOWLEDGED,
        notes="Urgent order, client wants fill by EOD",
    )
    assert event.notes == "Urgent order, client wants fill by EOD"


def test_lifecycle_event_expired():
    event = OrderLifecycleEvent(
        event_id="EVT-006",
        order_id="ORD-006",
        timestamp="2026-03-07T16:00:00Z",
        state=OrderLifecycleState.EXPIRED,
        missed_reason="Order time expired",
        missed_detail="GTC order expired at market close",
    )
    assert event.state == OrderLifecycleState.EXPIRED
    assert event.missed_reason == "Order time expired"


@pytest.mark.parametrize("state", list(OrderLifecycleState))
def test_lifecycle_event_accepts_all_states(state):
    event = OrderLifecycleEvent(
        event_id=f"EVT-{state.name}",
        order_id="ORD-PARAM",
        timestamp="2026-03-07T14:00:00Z",
        state=state,
    )
    assert event.state == state


def test_lifecycle_event_gas_order():
    event = OrderLifecycleEvent(
        event_id="EVT-GAS-001",
        order_id="ORD-GAS-100",
        timestamp="2026-03-07T08:30:00Z",
        state=OrderLifecycleState.WORKING,
        salesperson_id="SP-200",
        desk="Gas-South",
        instrument_category="BasisSwap",
        underlying_asset="HENRY_HUB",
        counterparty="SOUTHERN-GAS",
        notional_qty=50000.0,
        notional_unit="MMBtu",
        price=3.25,
        price_currency="USD",
        ev_amount=1000.0,
        ev_currency="USD",
    )
    assert event.instrument_category == "BasisSwap"
    assert event.underlying_asset == "HENRY_HUB"
    assert event.notional_unit == "MMBtu"
