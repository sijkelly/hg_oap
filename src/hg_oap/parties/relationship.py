"""
Trading relationship model for bilateral OTC commodity trading.

A trading relationship captures the bilateral arrangement between
an internal party (our legal entity) and an external party (the
counterparty).  This is the primary bridge between the party model
and the trade booking pipeline.

The relationship aggregates:

- The **internal party** — the swap dealer or trading entity.
- The **external party** — the counterparty.
- **Master agreements** — ISDA, NAESB, and/or EEI governing the
  relationship.
- **Operational attributes** — clearing status, drop-copy settings,
  and notification preferences.

In ``hgraph_platform_tools``, the trade header uses the
``internal_party`` / ``external_party`` split.  The
:class:`TradingRelationship` provides the domain-level link between
these identifiers and the full :class:`~hg_oap.parties.party.LegalEntity`
objects.
"""
from dataclasses import dataclass
from enum import Enum
from typing import Optional

from hg_oap.parties.agreement import MasterAgreement
from hg_oap.parties.party import LegalEntity
from hg_oap.utils.exprclass import ExprClass
from hgraph import CompoundScalar

__all__ = (
    "ClearingStatus",
    "TradingRelationship",
)


class ClearingStatus(Enum):
    """Whether trades under this relationship are cleared or bilateral.

    Dodd-Frank mandates central clearing for certain swap categories
    unless an end-user exemption applies.
    """

    CLEARED = "Cleared"
    BILATERAL = "Bilateral"
    EXEMPT = "Exempt"


@dataclass(frozen=True, kw_only=True)
class TradingRelationship(CompoundScalar, ExprClass):
    """
    A bilateral trading relationship between two legal entities.

    Captures all the static data needed to book and report trades
    between a specific pair of parties.  Each relationship is
    uniquely identified by the combination of
    ``internal_party.symbol`` and ``external_party.symbol``.

    :param internal_party: Our legal entity (the swap dealer).
    :param external_party: The counterparty.
    :param clearing_status: Whether trades are cleared or bilateral.
    :param isda: ISDA Master Agreement governing financial swaps.
    :param naesb: NAESB Base Contract governing physical gas.
    :param eei: EEI Master Agreement governing physical/financial power.
    :param dropcopy_enabled: Whether trade drop-copies are sent
        to the counterparty.
    :param internal_portfolio: Default internal portfolio/book
        for trades under this relationship.
    :param external_portfolio: Counterparty's portfolio reference.
    """

    internal_party: LegalEntity
    external_party: LegalEntity
    clearing_status: ClearingStatus = ClearingStatus.BILATERAL
    isda: Optional[MasterAgreement] = None
    naesb: Optional[MasterAgreement] = None
    eei: Optional[MasterAgreement] = None
    dropcopy_enabled: bool = False
    internal_portfolio: Optional[str] = None
    external_portfolio: Optional[str] = None
