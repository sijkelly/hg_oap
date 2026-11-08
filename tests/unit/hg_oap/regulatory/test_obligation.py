"""Tests for CFTC reporting obligation determination rules."""
import pytest

from hg_oap.parties.party import LegalEntity, PartyClassification
from hg_oap.parties.relationship import ClearingStatus, TradingRelationship
from hg_oap.regulatory.obligation import (
    ReportingSide,
    determine_reporting_counterparty,
    is_end_user_exception_eligible,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def _entity(symbol: str, classification: PartyClassification) -> LegalEntity:
    """Build a minimal LegalEntity for testing."""
    return LegalEntity(
        symbol=symbol,
        name=f"Test {symbol}",
        classification=classification,
        lei=f"{symbol.upper():>20s}".replace(" ", "0")[:20],
    )


def _relationship(
    int_class: PartyClassification,
    ext_class: PartyClassification,
    clearing: ClearingStatus = ClearingStatus.BILATERAL,
) -> TradingRelationship:
    """Build a TradingRelationship with the given party classifications."""
    return TradingRelationship(
        internal_party=_entity("INT", int_class),
        external_party=_entity("EXT", ext_class),
        clearing_status=clearing,
    )


# ===========================================================================
# determine_reporting_counterparty
# ===========================================================================


def test_reporting_side_is_frozen():
    side = ReportingSide(
        reporting_party=_entity("A", PartyClassification.SWAP_DEALER),
        non_reporting_party=_entity("B", PartyClassification.NON_FINANCIAL_END_USER),
        is_internal_reporter=True,
    )
    with pytest.raises(AttributeError):
        side.is_internal_reporter = False


@pytest.mark.parametrize(
    "int_class,ext_class,expected_is_internal",
    [
        # SD vs non-SD: SD always reports
        (PartyClassification.SWAP_DEALER, PartyClassification.NON_FINANCIAL_END_USER, True),
        (PartyClassification.SWAP_DEALER, PartyClassification.FINANCIAL_ENTITY, True),
        (PartyClassification.SWAP_DEALER, PartyClassification.MAJOR_SWAP_PARTICIPANT, True),
        # non-SD vs SD: SD (external) reports
        (PartyClassification.NON_FINANCIAL_END_USER, PartyClassification.SWAP_DEALER, False),
        (PartyClassification.FINANCIAL_ENTITY, PartyClassification.SWAP_DEALER, False),
        (PartyClassification.MAJOR_SWAP_PARTICIPANT, PartyClassification.SWAP_DEALER, False),
        # SD vs SD: internal party defaults as reporter
        (PartyClassification.SWAP_DEALER, PartyClassification.SWAP_DEALER, True),
        # MSP vs non-SD/non-MSP: MSP reports
        (PartyClassification.MAJOR_SWAP_PARTICIPANT, PartyClassification.NON_FINANCIAL_END_USER, True),
        (PartyClassification.MAJOR_SWAP_PARTICIPANT, PartyClassification.FINANCIAL_ENTITY, True),
        # non-SD/non-MSP vs MSP: MSP (external) reports
        (PartyClassification.NON_FINANCIAL_END_USER, PartyClassification.MAJOR_SWAP_PARTICIPANT, False),
        (PartyClassification.FINANCIAL_ENTITY, PartyClassification.MAJOR_SWAP_PARTICIPANT, False),
        # MSP vs MSP: internal defaults
        (PartyClassification.MAJOR_SWAP_PARTICIPANT, PartyClassification.MAJOR_SWAP_PARTICIPANT, True),
        # FE vs FE: internal defaults
        (PartyClassification.FINANCIAL_ENTITY, PartyClassification.FINANCIAL_ENTITY, True),
        # NFEU vs NFEU: internal defaults
        (PartyClassification.NON_FINANCIAL_END_USER, PartyClassification.NON_FINANCIAL_END_USER, True),
        # FE vs NFEU: internal defaults (no hierarchy between FE and NFEU)
        (PartyClassification.FINANCIAL_ENTITY, PartyClassification.NON_FINANCIAL_END_USER, True),
        (PartyClassification.NON_FINANCIAL_END_USER, PartyClassification.FINANCIAL_ENTITY, True),
    ],
)
def test_reporting_obligation(int_class, ext_class, expected_is_internal):
    rel = _relationship(int_class, ext_class)
    side = determine_reporting_counterparty(rel)

    assert isinstance(side, ReportingSide)
    assert side.is_internal_reporter == expected_is_internal

    if expected_is_internal:
        assert side.reporting_party is rel.internal_party
        assert side.non_reporting_party is rel.external_party
    else:
        assert side.reporting_party is rel.external_party
        assert side.non_reporting_party is rel.internal_party


def test_reporting_party_has_correct_classification():
    """When SD vs NFEU, the reporting party must be the SD."""
    rel = _relationship(PartyClassification.SWAP_DEALER, PartyClassification.NON_FINANCIAL_END_USER)
    side = determine_reporting_counterparty(rel)
    assert side.reporting_party.classification == PartyClassification.SWAP_DEALER
    assert side.non_reporting_party.classification == PartyClassification.NON_FINANCIAL_END_USER


# ===========================================================================
# is_end_user_exception_eligible
# ===========================================================================


def test_end_user_exception_nfeu_exempt():
    party = _entity("NFEU", PartyClassification.NON_FINANCIAL_END_USER)
    assert is_end_user_exception_eligible(party, ClearingStatus.EXEMPT) is True


def test_end_user_exception_nfeu_bilateral():
    """NFEU + BILATERAL does not qualify (must be EXEMPT)."""
    party = _entity("NFEU", PartyClassification.NON_FINANCIAL_END_USER)
    assert is_end_user_exception_eligible(party, ClearingStatus.BILATERAL) is False


def test_end_user_exception_nfeu_cleared():
    """NFEU + CLEARED does not qualify."""
    party = _entity("NFEU", PartyClassification.NON_FINANCIAL_END_USER)
    assert is_end_user_exception_eligible(party, ClearingStatus.CLEARED) is False


@pytest.mark.parametrize(
    "classification",
    [
        PartyClassification.SWAP_DEALER,
        PartyClassification.MAJOR_SWAP_PARTICIPANT,
        PartyClassification.FINANCIAL_ENTITY,
    ],
)
def test_end_user_exception_not_eligible_non_nfeu(classification):
    """Only NFEU parties may elect the end-user exception."""
    party = _entity("PARTY", classification)
    assert is_end_user_exception_eligible(party, ClearingStatus.EXEMPT) is False
