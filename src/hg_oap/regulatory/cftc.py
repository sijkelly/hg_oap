"""
CFTC swap reporting types under Dodd-Frank Parts 43 and 45.

Provides the foundational enums and record types for constructing
swap data reports to be submitted to a Swap Data Repository (SDR).

Part 43 -- Real-Time Public Reporting
--------------------------------------
Public dissemination data reported as soon as technologically
practicable (ASATP) after execution.  Contains a subset of trade
economics sufficient for price transparency, with block trade
masking for large transactions.

Part 45 -- SDR Reporting (Full Regulatory)
-------------------------------------------
Comprehensive creation data reported to an SDR for regulatory
oversight.  Contains all economic terms, party identifiers (LEI),
unique swap identifiers (USI/UTI), and lifecycle event tracking.
"""
from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum
from typing import Optional

from hg_oap.utils.exprclass import ExprClass
from hgraph import CompoundScalar

__all__ = (
    "ActionType",
    "BlockTradeIndicator",
    "CftcAssetClass",
    "EventType",
    "ExecutionVenueType",
    "Part43PublicReport",
    "Part45CreationReport",
    "PriceNotationType",
    "SettlementType",
)


# ---------------------------------------------------------------------------
# CFTC controlled vocabulary enums
# ---------------------------------------------------------------------------


class ActionType(Enum):
    """CFTC Part 45 action types for swap lifecycle events.

    Each submission to an SDR carries an action type indicating
    whether this is a new trade, a modification, a termination, etc.
    """

    NEWT = "NEWT"
    MODI = "MODI"
    TERM = "TERM"
    CORR = "CORR"


class EventType(Enum):
    """CFTC Part 45 event types classifying the nature of a swap lifecycle event."""

    TRAD = "TRAD"
    NOVA = "NOVA"
    COMP = "COMP"
    ETRM = "ETRM"
    CLRG = "CLRG"


class CftcAssetClass(Enum):
    """CFTC asset class taxonomy for swap categorisation.

    Used in both Part 43 (public dissemination) and Part 45
    (SDR reporting) to classify the broad product category.
    """

    INTEREST_RATE = "InterestRate"
    CREDIT = "Credit"
    EQUITY = "Equity"
    FX = "ForeignExchange"
    OTHER_COMMODITY = "OtherCommodity"
    ENERGY = "Energy"


class ExecutionVenueType(Enum):
    """Where the swap was executed.

    Determines reporting timing obligations and public
    dissemination treatment.
    """

    SEF = "SEF"
    DCM = "DCM"
    OFF_FACILITY = "Off"


class SettlementType(Enum):
    """Settlement method for SDR reporting."""

    CASH = "Cash"
    PHYSICAL = "Physical"
    OPTIONALLY_PHYSICAL = "OptionallyPhysical"


class PriceNotationType(Enum):
    """How the price is expressed in the report."""

    FIXED_PRICE = "FixedPrice"
    SPREAD = "Spread"
    INDEX = "Index"


class BlockTradeIndicator(Enum):
    """Whether the trade qualifies as a block trade under Part 43.

    Block trades above size thresholds receive delayed dissemination
    and capped notional amounts.
    """

    NOT_BLOCK = "N"
    BLOCK = "Y"
    LARGE_NOTIONAL = "LN"


# ---------------------------------------------------------------------------
# Part 43 -- Real-Time Public Dissemination Record
# ---------------------------------------------------------------------------


@dataclass(frozen=True, kw_only=True)
class Part43PublicReport(CompoundScalar, ExprClass):
    """
    Part 43 real-time public dissemination record.

    Contains the minimum fields required for public price
    transparency.  Block trade masking applies for trades
    exceeding applicable size thresholds.

    :param dissemination_id: SDR-assigned public dissemination identifier.
    :param original_dissemination_id: For amendments/corrections, the
        original dissemination ID being modified.
    :param asset_class: CFTC asset class.
    :param underlying_asset: Description of the underlying
        (e.g. ``"Natural Gas Henry Hub"``).
    :param action_type: NEWT, MODI, TERM, or CORR.
    :param execution_timestamp: UTC timestamp of trade execution.
    :param notional_amount: Notional quantity (may be capped for block trades).
    :param notional_unit: Unit of the notional quantity (e.g. ``"MMBtu"``).
    :param notional_currency: Currency code (e.g. ``"USD"``).
    :param price: Price value (fixed price or spread).
    :param price_unit: Unit of price (e.g. ``"USD/MMBtu"``).
    :param price_notation_type: How price is expressed.
    :param settlement_type: Cash or Physical.
    :param effective_date: Start date of the swap.
    :param termination_date: End date of the swap.
    :param tenor: Tenor string (e.g. ``"12M"``).
    :param payment_frequency: Payment frequency string (e.g. ``"Monthly"``).
    :param block_trade_indicator: Whether this is a block trade.
    :param execution_venue_type: SEF, DCM, or Off-facility.
    """

    dissemination_id: Optional[str] = None
    original_dissemination_id: Optional[str] = None
    asset_class: CftcAssetClass = CftcAssetClass.OTHER_COMMODITY
    underlying_asset: str = ""
    action_type: ActionType = ActionType.NEWT
    execution_timestamp: Optional[datetime] = None
    notional_amount: Optional[float] = None
    notional_unit: str = ""
    notional_currency: str = "USD"
    price: Optional[float] = None
    price_unit: str = ""
    price_notation_type: PriceNotationType = PriceNotationType.FIXED_PRICE
    settlement_type: SettlementType = SettlementType.CASH
    effective_date: Optional[date] = None
    termination_date: Optional[date] = None
    tenor: str = ""
    payment_frequency: str = ""
    block_trade_indicator: BlockTradeIndicator = BlockTradeIndicator.NOT_BLOCK
    execution_venue_type: ExecutionVenueType = ExecutionVenueType.OFF_FACILITY


# ---------------------------------------------------------------------------
# Part 45 -- SDR Creation Report
# ---------------------------------------------------------------------------


@dataclass(frozen=True, kw_only=True)
class Part45CreationReport(CompoundScalar, ExprClass):
    """
    Part 45 swap creation data submitted to a Swap Data Repository.

    Comprehensive record containing all economic terms, party
    identifiers, unique identifiers, and clearing information
    required for regulatory oversight.

    :param usi: Unique Swap Identifier (namespace prefix + alphanumeric, max 52 chars).
    :param uti: Unique Transaction Identifier (ISO 23897, same format as USI).
    :param upi: Unique Product Identifier (ISO 4914, from ANNA DSB).
    :param prior_usi: For lifecycle events referencing a prior trade.
    :param action_type: NEWT, MODI, TERM, CORR.
    :param event_type: TRAD, NOVA, COMP, ETRM, CLRG.
    :param event_timestamp: UTC timestamp of the lifecycle event.
    :param execution_timestamp: UTC timestamp of original execution.
    :param reporting_counterparty_lei: LEI of the reporting counterparty.
    :param non_reporting_counterparty_lei: LEI of the non-reporting counterparty.
    :param reporting_counterparty_classification: Dodd-Frank classification of reporter.
    :param non_reporting_counterparty_classification: Classification of non-reporter.
    :param reporting_counterparty_side: Which side the reporter is on (e.g. ``"Payer"``).
    :param asset_class: CFTC asset class.
    :param underlying_asset: Description of the underlying.
    :param settlement_type: Cash or Physical.
    :param effective_date: Start date.
    :param termination_date: End date.
    :param notional_amount: Notional quantity.
    :param notional_unit: Unit of notional.
    :param notional_currency: Currency code.
    :param price: Fixed price or spread.
    :param price_unit: Unit of price.
    :param price_notation_type: How price is expressed.
    :param floating_rate_index: Index reference for floating leg.
    :param spread: Spread over floating index (if any).
    :param payment_frequency: Payment frequency.
    :param clearing_status: Cleared, Bilateral, or Exempt.
    :param clearing_venue: CCP/DCO name if cleared.
    :param end_user_exception: Whether end-user clearing exception elected.
    :param execution_venue_type: SEF, DCM, or Off-facility.
    :param execution_venue_name: Name of SEF/DCM if applicable.
    :param block_trade_indicator: Block trade status.
    :param collateralisation: Whether collateral is posted.
    :param master_agreement_type: ISDA, NAESB, EEI, etc.
    :param master_agreement_version: Version string (e.g. ``"2002"``).
    """

    # -- Identifiers --
    usi: str = ""
    uti: str = ""
    upi: str = ""
    prior_usi: Optional[str] = None

    # -- Action / event --
    action_type: ActionType = ActionType.NEWT
    event_type: EventType = EventType.TRAD
    event_timestamp: Optional[datetime] = None
    execution_timestamp: Optional[datetime] = None

    # -- Parties --
    reporting_counterparty_lei: str = ""
    non_reporting_counterparty_lei: str = ""
    reporting_counterparty_classification: str = ""
    non_reporting_counterparty_classification: str = ""
    reporting_counterparty_side: str = ""

    # -- Product --
    asset_class: CftcAssetClass = CftcAssetClass.OTHER_COMMODITY
    underlying_asset: str = ""
    settlement_type: SettlementType = SettlementType.CASH
    effective_date: Optional[date] = None
    termination_date: Optional[date] = None

    # -- Economics --
    notional_amount: Optional[float] = None
    notional_unit: str = ""
    notional_currency: str = "USD"
    price: Optional[float] = None
    price_unit: str = ""
    price_notation_type: PriceNotationType = PriceNotationType.FIXED_PRICE
    floating_rate_index: str = ""
    spread: Optional[float] = None
    payment_frequency: str = ""

    # -- Clearing --
    clearing_status: str = ""
    clearing_venue: Optional[str] = None
    end_user_exception: bool = False

    # -- Execution --
    execution_venue_type: ExecutionVenueType = ExecutionVenueType.OFF_FACILITY
    execution_venue_name: Optional[str] = None
    block_trade_indicator: BlockTradeIndicator = BlockTradeIndicator.NOT_BLOCK

    # -- Legal --
    collateralisation: Optional[str] = None
    master_agreement_type: Optional[str] = None
    master_agreement_version: Optional[str] = None
