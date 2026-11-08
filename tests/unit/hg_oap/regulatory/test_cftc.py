"""Tests for CFTC swap reporting enums and report record types."""
import pytest
from datetime import date, datetime

from hg_oap.regulatory.cftc import (
    ActionType,
    BlockTradeIndicator,
    CftcAssetClass,
    EventType,
    ExecutionVenueType,
    Part43PublicReport,
    Part45CreationReport,
    PriceNotationType,
    SettlementType,
)


# ===========================================================================
# Enum counts
# ===========================================================================


def test_action_type_count():
    assert len(ActionType) == 4


def test_event_type_count():
    assert len(EventType) == 5


def test_asset_class_count():
    assert len(CftcAssetClass) == 6


def test_execution_venue_type_count():
    assert len(ExecutionVenueType) == 3


def test_settlement_type_count():
    assert len(SettlementType) == 3


def test_price_notation_type_count():
    assert len(PriceNotationType) == 3


def test_block_trade_indicator_count():
    assert len(BlockTradeIndicator) == 3


# ===========================================================================
# Enum values
# ===========================================================================


@pytest.mark.parametrize(
    "member,expected",
    [
        (ActionType.NEWT, "NEWT"),
        (ActionType.MODI, "MODI"),
        (ActionType.TERM, "TERM"),
        (ActionType.CORR, "CORR"),
    ],
)
def test_action_type_values(member, expected):
    assert member.value == expected


@pytest.mark.parametrize(
    "member,expected",
    [
        (EventType.TRAD, "TRAD"),
        (EventType.NOVA, "NOVA"),
        (EventType.COMP, "COMP"),
        (EventType.ETRM, "ETRM"),
        (EventType.CLRG, "CLRG"),
    ],
)
def test_event_type_values(member, expected):
    assert member.value == expected


@pytest.mark.parametrize(
    "member,expected",
    [
        (CftcAssetClass.INTEREST_RATE, "InterestRate"),
        (CftcAssetClass.CREDIT, "Credit"),
        (CftcAssetClass.EQUITY, "Equity"),
        (CftcAssetClass.FX, "ForeignExchange"),
        (CftcAssetClass.OTHER_COMMODITY, "OtherCommodity"),
        (CftcAssetClass.ENERGY, "Energy"),
    ],
)
def test_asset_class_values(member, expected):
    assert member.value == expected


@pytest.mark.parametrize(
    "member,expected",
    [
        (ExecutionVenueType.SEF, "SEF"),
        (ExecutionVenueType.DCM, "DCM"),
        (ExecutionVenueType.OFF_FACILITY, "Off"),
    ],
)
def test_execution_venue_type_values(member, expected):
    assert member.value == expected


@pytest.mark.parametrize(
    "member,expected",
    [
        (SettlementType.CASH, "Cash"),
        (SettlementType.PHYSICAL, "Physical"),
        (SettlementType.OPTIONALLY_PHYSICAL, "OptionallyPhysical"),
    ],
)
def test_settlement_type_values(member, expected):
    assert member.value == expected


@pytest.mark.parametrize(
    "member,expected",
    [
        (PriceNotationType.FIXED_PRICE, "FixedPrice"),
        (PriceNotationType.SPREAD, "Spread"),
        (PriceNotationType.INDEX, "Index"),
    ],
)
def test_price_notation_type_values(member, expected):
    assert member.value == expected


@pytest.mark.parametrize(
    "member,expected",
    [
        (BlockTradeIndicator.NOT_BLOCK, "N"),
        (BlockTradeIndicator.BLOCK, "Y"),
        (BlockTradeIndicator.LARGE_NOTIONAL, "LN"),
    ],
)
def test_block_trade_indicator_values(member, expected):
    assert member.value == expected


# ===========================================================================
# Part43PublicReport
# ===========================================================================


def test_part43_creation_with_all_fields():
    report = Part43PublicReport(
        dissemination_id="D001",
        asset_class=CftcAssetClass.ENERGY,
        underlying_asset="Natural Gas Henry Hub",
        action_type=ActionType.NEWT,
        execution_timestamp=datetime(2026, 1, 5, 14, 30, 0),
        notional_amount=10000.0,
        notional_unit="MMBtu",
        notional_currency="USD",
        price=3.50,
        price_unit="USD/MMBtu",
        price_notation_type=PriceNotationType.FIXED_PRICE,
        settlement_type=SettlementType.CASH,
        effective_date=date(2026, 2, 1),
        termination_date=date(2026, 12, 31),
        tenor="11M",
        payment_frequency="Monthly",
        block_trade_indicator=BlockTradeIndicator.NOT_BLOCK,
        execution_venue_type=ExecutionVenueType.OFF_FACILITY,
    )
    assert report.dissemination_id == "D001"
    assert report.asset_class == CftcAssetClass.ENERGY
    assert report.notional_amount == 10000.0
    assert report.price == 3.50
    assert report.settlement_type == SettlementType.CASH


def test_part43_default_values():
    report = Part43PublicReport()
    assert report.dissemination_id is None
    assert report.asset_class == CftcAssetClass.OTHER_COMMODITY
    assert report.action_type == ActionType.NEWT
    assert report.notional_currency == "USD"
    assert report.block_trade_indicator == BlockTradeIndicator.NOT_BLOCK
    assert report.execution_venue_type == ExecutionVenueType.OFF_FACILITY


def test_part43_is_frozen():
    report = Part43PublicReport()
    with pytest.raises(AttributeError):
        report.dissemination_id = "CHANGED"


# ===========================================================================
# Part45CreationReport
# ===========================================================================


def test_part45_creation_with_all_fields():
    report = Part45CreationReport(
        usi="ABCDEFGHIJKLMNOPQRST" + "SUFFIX12345678901234",
        uti="ABCDEFGHIJKLMNOPQRST" + "SUFFIX12345678901234",
        upi="QCFXFL_NG_HH_FI",
        action_type=ActionType.NEWT,
        event_type=EventType.TRAD,
        event_timestamp=datetime(2026, 1, 5, 14, 30, 0),
        execution_timestamp=datetime(2026, 1, 5, 14, 30, 0),
        reporting_counterparty_lei="ABCDEFGHIJKLMNOPQRST",
        non_reporting_counterparty_lei="12345678901234567890",
        reporting_counterparty_classification="SD",
        non_reporting_counterparty_classification="NFEU",
        reporting_counterparty_side="Payer",
        asset_class=CftcAssetClass.ENERGY,
        underlying_asset="Natural Gas Henry Hub",
        settlement_type=SettlementType.CASH,
        effective_date=date(2026, 2, 1),
        termination_date=date(2026, 12, 31),
        notional_amount=10000.0,
        notional_unit="MMBtu",
        notional_currency="USD",
        price=3.50,
        price_unit="USD/MMBtu",
        price_notation_type=PriceNotationType.FIXED_PRICE,
        floating_rate_index="NATURAL_GAS-HENRY_HUB",
        spread=None,
        payment_frequency="Monthly",
        clearing_status="Bilateral",
        clearing_venue=None,
        end_user_exception=False,
        execution_venue_type=ExecutionVenueType.OFF_FACILITY,
        block_trade_indicator=BlockTradeIndicator.NOT_BLOCK,
        master_agreement_type="ISDA",
        master_agreement_version="2002",
    )
    assert report.usi.startswith("ABCDEFGHIJKLMNOPQRST")
    assert report.reporting_counterparty_lei == "ABCDEFGHIJKLMNOPQRST"
    assert report.asset_class == CftcAssetClass.ENERGY
    assert report.clearing_status == "Bilateral"
    assert report.master_agreement_type == "ISDA"


def test_part45_default_values():
    report = Part45CreationReport()
    assert report.usi == ""
    assert report.action_type == ActionType.NEWT
    assert report.event_type == EventType.TRAD
    assert report.notional_currency == "USD"
    assert report.end_user_exception is False
    assert report.execution_venue_type == ExecutionVenueType.OFF_FACILITY
    assert report.block_trade_indicator == BlockTradeIndicator.NOT_BLOCK


def test_part45_is_frozen():
    report = Part45CreationReport()
    with pytest.raises(AttributeError):
        report.usi = "CHANGED"


def test_part45_is_hashable():
    report = Part45CreationReport()
    assert hash(report) is not None
