"""
Operational credit limit and utilization types for counterparty credit management.

Provides :class:`CompoundScalar` types representing credit limits approved
by the credit committee and real-time utilization snapshots from an external
credit system.  These are *operational* credit concepts — distinct from the
*contractual* credit terms on :class:`~hg_oap.parties.agreement.MasterAgreement`
(``credit_support_annex``, ``threshold_amount``).

Credit Limit Types
------------------

A swap dealer typically maintains several credit limit types per counterparty:

- **Bilateral** — unsecured credit limit for bilateral OTC trades.
- **Cleared** — limit for centrally cleared trades (through a DCO).
- **Total** — aggregate limit across all trade types.
- **Intraday** — short-lived limit for intraday exposure spikes.
- **Settlement** — limit for settlement/delivery risk.

Credit Status
-------------

- **Active** — limit is in force and available for trading.
- **Suspended** — limit temporarily frozen (e.g. pending review).
- **Breach** — utilization has exceeded the approved limit.
- **Expired** — limit has passed its expiry date.
"""

from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Optional

from hg_oap.utils.exprclass import ExprClass
from hgraph import CompoundScalar

__all__ = (
    "CreditLimitType",
    "CreditStatus",
    "CreditLimit",
    "CreditUtilization",
)


class CreditLimitType(Enum):
    """Type of credit limit maintained per counterparty."""

    BILATERAL = "Bilateral"
    CLEARED = "Cleared"
    TOTAL = "Total"
    INTRADAY = "Intraday"
    SETTLEMENT = "Settlement"


class CreditStatus(Enum):
    """Lifecycle status of a credit limit."""

    ACTIVE = "Active"
    SUSPENDED = "Suspended"
    BREACH = "Breach"
    EXPIRED = "Expired"


@dataclass(frozen=True, kw_only=True)
class CreditLimit(CompoundScalar, ExprClass):
    """
    An approved credit line for a counterparty.

    Represents a credit limit set by the credit committee and maintained
    in the external credit system.  A counterparty may have multiple
    limits of different types (e.g. bilateral and cleared).

    :param counterparty_symbol: References a
        :class:`~hg_oap.parties.party.LegalEntity`.
    :param limit_type: Classification of the credit limit.
    :param limit_amount: Approved limit amount.
    :param limit_currency: ISO currency code (e.g. ``"USD"``).
    :param effective_date: Date the limit becomes active.
    :param expiry_date: Date the limit expires.
    :param status: Lifecycle status.
    :param approved_by: Approving authority (e.g. ``"Credit Committee"``).
    :param last_review_date: Most recent review date.
    """

    counterparty_symbol: str
    limit_type: CreditLimitType
    limit_amount: float
    limit_currency: str = "USD"
    effective_date: Optional[date] = None
    expiry_date: Optional[date] = None
    status: CreditStatus = CreditStatus.ACTIVE
    approved_by: Optional[str] = None
    last_review_date: Optional[date] = None


@dataclass(frozen=True, kw_only=True)
class CreditUtilization(CompoundScalar, ExprClass):
    """
    A point-in-time snapshot of credit usage for a counterparty.

    Published by the external credit system at regular intervals,
    this provides the salesperson with a quick view of how much
    credit is available for a given counterparty.

    :param counterparty_symbol: References a
        :class:`~hg_oap.parties.party.LegalEntity`.
    :param utilized_amount: Current credit consumption.
    :param utilization_currency: ISO currency code.
    :param limit_amount: Denormalised approved limit for quick display.
    :param available_amount: Remaining available credit
        (``limit_amount - utilized_amount``).
    :param utilization_percentage: Usage as a percentage (0–100).
    :param as_of_timestamp: ISO 8601 timestamp of the snapshot.
    """

    counterparty_symbol: str
    utilized_amount: float
    utilization_currency: str = "USD"
    limit_amount: float = 0.0
    available_amount: float = 0.0
    utilization_percentage: float = 0.0
    as_of_timestamp: Optional[str] = None
