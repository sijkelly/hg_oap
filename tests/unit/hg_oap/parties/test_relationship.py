"""Tests for the trading relationship model."""
from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from hg_oap.parties.agreement import MasterAgreement, MasterAgreementType
from hg_oap.parties.party import LegalEntity, Party, PartyClassification
from hg_oap.parties.relationship import ClearingStatus, TradingRelationship


# ---------------------------------------------------------------------------
# ClearingStatus enum
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "member,value",
    [
        (ClearingStatus.CLEARED, "Cleared"),
        (ClearingStatus.BILATERAL, "Bilateral"),
        (ClearingStatus.EXEMPT, "Exempt"),
    ],
)
def test_clearing_status_values(member, value):
    assert member.value == value


def test_clearing_status_count():
    assert len(ClearingStatus) == 3


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def dealer():
    return LegalEntity(
        symbol="DEALER",
        name="Acme Energy Trading LLC",
        classification=PartyClassification.SWAP_DEALER,
        lei="529900ACMEDEALER0LEI",
        jurisdiction="US",
        registration_id="NFA-0012345",
    )


@pytest.fixture()
def utility():
    return LegalEntity(
        symbol="UTIL",
        name="SunState Electric Co",
        classification=PartyClassification.NON_FINANCIAL_END_USER,
        lei="529900SUNSTATEUTL0LEI",
        jurisdiction="US",
    )


@pytest.fixture()
def isda():
    return MasterAgreement(
        agreement_type=MasterAgreementType.ISDA,
        agreement_date=date(2021, 1, 15),
        version="2002",
        credit_support_annex=True,
        threshold_amount=5_000_000.0,
        governing_law="New York",
    )


@pytest.fixture()
def naesb():
    return MasterAgreement(
        agreement_type=MasterAgreementType.NAESB,
        agreement_date=date(2020, 6, 1),
        version="2006",
        governing_law="New York",
    )


# ---------------------------------------------------------------------------
# TradingRelationship
# ---------------------------------------------------------------------------


def test_relationship_creation(dealer, utility, isda, naesb):
    rel = TradingRelationship(
        internal_party=dealer,
        external_party=utility,
        clearing_status=ClearingStatus.BILATERAL,
        isda=isda,
        naesb=naesb,
        internal_portfolio="POWER_DESK",
        external_portfolio="UTIL_HEDGE",
    )
    assert rel.internal_party == dealer
    assert rel.external_party == utility
    assert rel.clearing_status == ClearingStatus.BILATERAL
    assert rel.isda == isda
    assert rel.naesb == naesb
    assert rel.internal_portfolio == "POWER_DESK"
    assert rel.external_portfolio == "UTIL_HEDGE"


def test_relationship_internal_is_legal_entity(dealer, utility):
    rel = TradingRelationship(internal_party=dealer, external_party=utility)
    assert isinstance(rel.internal_party, LegalEntity)
    assert isinstance(rel.internal_party, Party)


def test_relationship_external_is_legal_entity(dealer, utility):
    rel = TradingRelationship(internal_party=dealer, external_party=utility)
    assert isinstance(rel.external_party, LegalEntity)
    assert isinstance(rel.external_party, Party)


def test_relationship_defaults(dealer, utility):
    rel = TradingRelationship(internal_party=dealer, external_party=utility)
    assert rel.clearing_status == ClearingStatus.BILATERAL
    assert rel.isda is None
    assert rel.naesb is None
    assert rel.eei is None
    assert rel.dropcopy_enabled is False
    assert rel.internal_portfolio is None
    assert rel.external_portfolio is None


def test_relationship_is_frozen(dealer, utility):
    rel = TradingRelationship(internal_party=dealer, external_party=utility)
    with pytest.raises(FrozenInstanceError):
        rel.clearing_status = ClearingStatus.CLEARED


def test_relationship_equality(dealer, utility, isda):
    rel1 = TradingRelationship(
        internal_party=dealer, external_party=utility, isda=isda,
    )
    rel2 = TradingRelationship(
        internal_party=dealer, external_party=utility, isda=isda,
    )
    assert rel1 == rel2


def test_relationship_inequality_on_counterparty(dealer, utility):
    other = LegalEntity(
        symbol="OTHER",
        name="Other Corp",
        classification=PartyClassification.FINANCIAL_ENTITY,
    )
    rel1 = TradingRelationship(internal_party=dealer, external_party=utility)
    rel2 = TradingRelationship(internal_party=dealer, external_party=other)
    assert rel1 != rel2


def test_relationship_is_hashable(dealer, utility):
    rel = TradingRelationship(internal_party=dealer, external_party=utility)
    assert hash(rel) is not None
    assert rel in {rel}


def test_relationship_with_all_agreements(dealer, utility, isda, naesb):
    eei = MasterAgreement(
        agreement_type=MasterAgreementType.EEI,
        agreement_date=date(2022, 9, 1),
        version="2.1",
    )
    rel = TradingRelationship(
        internal_party=dealer,
        external_party=utility,
        isda=isda,
        naesb=naesb,
        eei=eei,
    )
    assert rel.isda.agreement_type == MasterAgreementType.ISDA
    assert rel.naesb.agreement_type == MasterAgreementType.NAESB
    assert rel.eei.agreement_type == MasterAgreementType.EEI


def test_relationship_cleared(dealer, utility, isda):
    rel = TradingRelationship(
        internal_party=dealer,
        external_party=utility,
        clearing_status=ClearingStatus.CLEARED,
        isda=isda,
    )
    assert rel.clearing_status == ClearingStatus.CLEARED


def test_relationship_exempt_end_user(dealer, utility):
    rel = TradingRelationship(
        internal_party=dealer,
        external_party=utility,
        clearing_status=ClearingStatus.EXEMPT,
    )
    assert rel.clearing_status == ClearingStatus.EXEMPT
    assert rel.external_party.classification == PartyClassification.NON_FINANCIAL_END_USER


def test_relationship_dropcopy(dealer, utility):
    rel = TradingRelationship(
        internal_party=dealer,
        external_party=utility,
        dropcopy_enabled=True,
    )
    assert rel.dropcopy_enabled is True


@pytest.mark.parametrize("status", list(ClearingStatus))
def test_relationship_accepts_all_clearing_statuses(dealer, utility, status):
    rel = TradingRelationship(
        internal_party=dealer,
        external_party=utility,
        clearing_status=status,
    )
    assert rel.clearing_status == status


def test_relationship_party_lei_accessible(dealer, utility):
    """LEI should be accessible through the relationship."""
    rel = TradingRelationship(internal_party=dealer, external_party=utility)
    assert rel.internal_party.lei == "529900ACMEDEALER0LEI"
    assert rel.external_party.lei == "529900SUNSTATEUTL0LEI"


def test_relationship_party_symbols_accessible(dealer, utility):
    """Symbols provide the bridge to hgraph_platform_tools trade header."""
    rel = TradingRelationship(internal_party=dealer, external_party=utility)
    # These map to internal_party / external_party in the trade header
    assert rel.internal_party.symbol == "DEALER"
    assert rel.external_party.symbol == "UTIL"
