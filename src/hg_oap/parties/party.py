"""
Market participant and legal entity abstractions for commodity trading.

Provides the foundational types for representing the parties involved
in OTC and exchange-traded commodity transactions.  In a swap dealer
context every trade has an *internal* party (our legal entity) and an
*external* party (the counterparty).

Dodd-Frank Classification
--------------------------

The Commodity Futures Trading Commission (CFTC) classifies market
participants for regulatory purposes:

- **Swap Dealer (SD)** — entity that holds itself out as a dealer in
  swaps, makes a market, or regularly enters swaps with counterparties.
- **Major Swap Participant (MSP)** — non-dealer with a substantial
  position in swaps, or whose swaps create substantial counterparty
  exposure.
- **Financial Entity** — swap dealer, MSP, commodity pool, private fund,
  employee benefit plan, or any entity predominantly engaged in banking
  or financial activities.
- **Non-Financial End User** — a commercial entity using swaps to hedge
  commercial risk (e.g. a utility, producer, or manufacturer).

Party Roles
-----------

In any given trade a party takes one or more roles:

- **Payer / Receiver** — the fixed-rate payer or receiver in a swap.
- **Buyer / Seller** — the buyer or seller in a forward, option, or
  physical transaction.
- **Clearing Member** — a party that clears trades through a DCO.
- **Executing Broker** — intermediary executing the trade on behalf of
  a principal.
"""
from dataclasses import dataclass
from enum import Enum
from typing import Optional

from hg_oap.utils.exprclass import ExprClass
from hgraph import CompoundScalar

__all__ = (
    "PartyClassification",
    "PartyRole",
    "Party",
    "LegalEntity",
)


class PartyClassification(Enum):
    """Dodd-Frank classification of a market participant.

    Used for CFTC regulatory reporting and determines trade
    reporting obligations, clearing requirements, and margin rules.
    """

    SWAP_DEALER = "SD"
    MAJOR_SWAP_PARTICIPANT = "MSP"
    FINANCIAL_ENTITY = "FE"
    NON_FINANCIAL_END_USER = "NFEU"


class PartyRole(Enum):
    """Role a party plays in a specific trade.

    A party may play different roles in different trades —
    e.g. a swap dealer is the *payer* on one trade and the
    *receiver* on another.
    """

    BUYER = "Buyer"
    SELLER = "Seller"
    PAYER = "Payer"
    RECEIVER = "Receiver"
    CLEARING_MEMBER = "Clearing Member"
    EXECUTING_BROKER = "Executing Broker"


@dataclass(frozen=True, kw_only=True)
class Party(CompoundScalar, ExprClass):
    """
    A market participant that can be involved in trades.

    Parties are not tradable instruments or holdable assets.
    They represent the legal or natural persons on each side
    of a transaction.

    :param symbol: Short identifier (e.g. ``"ACME"``, ``"MS"``).
    :param name: Full legal or display name.
    :param classification: Dodd-Frank market participant category.
    """

    symbol: str
    name: str
    classification: PartyClassification


@dataclass(frozen=True, kw_only=True)
class LegalEntity(Party):
    """
    A juridical person with regulatory identifiers.

    Extends :class:`Party` with the identifiers required for
    regulatory reporting under Dodd-Frank / EMIR.

    :param lei: ISO 17442 Legal Entity Identifier (20 characters).
        Required for CFTC swap reporting.
    :param jurisdiction: Regulatory jurisdiction code
        (e.g. ``"US"``, ``"UK"``, ``"EU"``).
    :param registration_id: Primary regulatory registration
        (e.g. NFA ID for US swap dealers).
    :param tax_id: Tax identification number (EIN for US entities).
    :param address: Registered business address.
    """

    lei: Optional[str] = None
    jurisdiction: Optional[str] = None
    registration_id: Optional[str] = None
    tax_id: Optional[str] = None
    address: Optional[str] = None
