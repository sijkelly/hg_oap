"""
CFTC reporting obligation determination for swap transactions.

Under Dodd-Frank, the reporting counterparty for a swap is
determined by a hierarchy based on the classification of each
party:

1. SD vs SD -- reporting party agreed between parties or first
   contact.  For our system, we default to the internal party
   (our swap dealer) as the reporter.
2. SD vs non-SD -- the SD always reports.
3. SD vs MSP -- the SD reports.
4. MSP vs non-SD/non-MSP -- the MSP reports.
5. Non-SD/non-MSP vs non-SD/non-MSP -- reporting party agreed
   between parties.

This module also determines whether the end-user clearing
exception may apply (for NFEU counterparties hedging
commercial risk).
"""
from dataclasses import dataclass

from hg_oap.parties.party import LegalEntity, PartyClassification
from hg_oap.parties.relationship import ClearingStatus, TradingRelationship
from hg_oap.utils.exprclass import ExprClass
from hgraph import CompoundScalar

__all__ = (
    "ReportingSide",
    "determine_reporting_counterparty",
    "is_end_user_exception_eligible",
)

_SD = PartyClassification.SWAP_DEALER
_MSP = PartyClassification.MAJOR_SWAP_PARTICIPANT


@dataclass(frozen=True, kw_only=True)
class ReportingSide(CompoundScalar, ExprClass):
    """
    Result of reporting obligation determination.

    :param reporting_party: The party required to report to the SDR.
    :param non_reporting_party: The other party.
    :param is_internal_reporter: Whether our entity (the internal party)
        is the reporting counterparty.
    """

    reporting_party: LegalEntity
    non_reporting_party: LegalEntity
    is_internal_reporter: bool


def determine_reporting_counterparty(relationship: TradingRelationship) -> ReportingSide:
    """
    Determine which party has the reporting obligation.

    Applies the CFTC reporting hierarchy:

    - SD reports against non-SD and MSP.
    - MSP reports against non-SD/non-MSP.
    - SD vs SD: internal party (our entity) reports by default.
    - Non-SD/non-MSP vs non-SD/non-MSP: internal party by default.

    :param relationship: The bilateral trading relationship.
    :returns: A :class:`ReportingSide` indicating the reporting party.
    """
    int_class = relationship.internal_party.classification
    ext_class = relationship.external_party.classification

    # SD always reports against non-SD
    if int_class == _SD and ext_class != _SD:
        return ReportingSide(
            reporting_party=relationship.internal_party,
            non_reporting_party=relationship.external_party,
            is_internal_reporter=True,
        )
    if ext_class == _SD and int_class != _SD:
        return ReportingSide(
            reporting_party=relationship.external_party,
            non_reporting_party=relationship.internal_party,
            is_internal_reporter=False,
        )

    # SD vs SD: default to internal party
    if int_class == _SD and ext_class == _SD:
        return ReportingSide(
            reporting_party=relationship.internal_party,
            non_reporting_party=relationship.external_party,
            is_internal_reporter=True,
        )

    # MSP vs non-SD/non-MSP: MSP reports
    if int_class == _MSP and ext_class not in (_SD, _MSP):
        return ReportingSide(
            reporting_party=relationship.internal_party,
            non_reporting_party=relationship.external_party,
            is_internal_reporter=True,
        )
    if ext_class == _MSP and int_class not in (_SD, _MSP):
        return ReportingSide(
            reporting_party=relationship.external_party,
            non_reporting_party=relationship.internal_party,
            is_internal_reporter=False,
        )

    # Fallback (MSP vs MSP, FE vs FE, NFEU vs NFEU, etc.):
    # internal party reports by default
    return ReportingSide(
        reporting_party=relationship.internal_party,
        non_reporting_party=relationship.external_party,
        is_internal_reporter=True,
    )


def is_end_user_exception_eligible(party: LegalEntity, clearing_status: ClearingStatus) -> bool:
    """
    Determine if a party may elect the end-user clearing exception.

    The end-user exception under Dodd-Frank section 723 allows
    non-financial end users (NFEU) to elect not to clear swaps
    that are used to hedge or mitigate commercial risk, provided
    the relationship clearing status is EXEMPT.

    :param party: The counterparty to evaluate.
    :param clearing_status: The clearing status of the relationship.
    :returns: ``True`` if the party is NFEU and clearing status is EXEMPT.
    """
    return party.classification == PartyClassification.NON_FINANCIAL_END_USER and clearing_status == ClearingStatus.EXEMPT
