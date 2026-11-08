"""
Master agreement abstractions for OTC commodity trading.

In OTC energy markets, trades between two parties are governed by
a master agreement that defines the legal framework, netting rights,
credit terms, and default provisions.  The two dominant master
agreements in US energy markets are:

- **ISDA Master Agreement** — published by the International Swaps
  and Derivatives Association.  Used for financial (cash-settled)
  swaps and options.  The 2002 version is standard for energy
  derivatives.

- **NAESB Base Contract** — published by the North American Energy
  Standards Board.  Used for physical natural gas transactions
  (buy/sell agreements for physical delivery).

- **EEI Master Agreement** — published by the Edison Electric
  Institute.  Used for physical and financial power transactions.

Each bilateral trading relationship is governed by at most one
master agreement per agreement type (e.g. a dealer may have both
an ISDA and a NAESB with the same counterparty).
"""
from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Optional

from hg_oap.utils.exprclass import ExprClass
from hgraph import CompoundScalar

__all__ = (
    "MasterAgreementType",
    "MasterAgreement",
)


class MasterAgreementType(Enum):
    """Standard master agreement frameworks for OTC energy trading.

    Each type governs a distinct class of transactions and defines
    the legal terms, netting provisions, and default remedies.
    """

    ISDA = "ISDA"
    NAESB = "NAESB"
    EEI = "EEI"


@dataclass(frozen=True, kw_only=True)
class MasterAgreement(CompoundScalar, ExprClass):
    """
    Reference to a master agreement governing a trading relationship.

    A master agreement is the umbrella contract between two parties
    under which individual trades (confirmations) are executed.  It
    defines credit support, netting, events of default, and other
    legal terms.

    :param agreement_type: The type of master agreement.
    :param agreement_date: Date the agreement was executed.
    :param version: Agreement version (e.g. ``"2002"`` for ISDA 2002).
    :param credit_support_annex: Whether a CSA/credit annex is in place.
    :param threshold_amount: Credit threshold before margin is required.
    :param governing_law: Governing law jurisdiction
        (e.g. ``"New York"``, ``"English"``).
    """

    agreement_type: MasterAgreementType
    agreement_date: Optional[date] = None
    version: Optional[str] = None
    credit_support_annex: bool = False
    threshold_amount: Optional[float] = None
    governing_law: Optional[str] = None
