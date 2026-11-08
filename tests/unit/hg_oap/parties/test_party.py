"""Tests for the party and legal entity domain model."""
from dataclasses import FrozenInstanceError

import pytest

from hg_oap.parties.party import (
    LegalEntity,
    Party,
    PartyClassification,
    PartyRole,
)


# ---------------------------------------------------------------------------
# PartyClassification enum
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "member,value",
    [
        (PartyClassification.SWAP_DEALER, "SD"),
        (PartyClassification.MAJOR_SWAP_PARTICIPANT, "MSP"),
        (PartyClassification.FINANCIAL_ENTITY, "FE"),
        (PartyClassification.NON_FINANCIAL_END_USER, "NFEU"),
    ],
)
def test_party_classification_values(member, value):
    assert member.value == value


def test_party_classification_count():
    assert len(PartyClassification) == 4


# ---------------------------------------------------------------------------
# PartyRole enum
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "member,value",
    [
        (PartyRole.BUYER, "Buyer"),
        (PartyRole.SELLER, "Seller"),
        (PartyRole.PAYER, "Payer"),
        (PartyRole.RECEIVER, "Receiver"),
        (PartyRole.CLEARING_MEMBER, "Clearing Member"),
        (PartyRole.EXECUTING_BROKER, "Executing Broker"),
    ],
)
def test_party_role_values(member, value):
    assert member.value == value


def test_party_role_count():
    assert len(PartyRole) == 6


# ---------------------------------------------------------------------------
# Party
# ---------------------------------------------------------------------------


def _make_party(**overrides):
    defaults = dict(
        symbol="ACME",
        name="Acme Energy Corp",
        classification=PartyClassification.NON_FINANCIAL_END_USER,
    )
    defaults.update(overrides)
    return Party(**defaults)


def test_party_creation():
    p = _make_party()
    assert p.symbol == "ACME"
    assert p.name == "Acme Energy Corp"
    assert p.classification == PartyClassification.NON_FINANCIAL_END_USER


def test_party_is_frozen():
    p = _make_party()
    with pytest.raises(FrozenInstanceError):
        p.symbol = "OTHER"


def test_party_equality():
    p1 = _make_party()
    p2 = _make_party()
    assert p1 == p2


def test_party_inequality_on_symbol():
    p1 = _make_party(symbol="A")
    p2 = _make_party(symbol="B")
    assert p1 != p2


def test_party_is_hashable():
    p = _make_party()
    assert hash(p) is not None
    assert p in {p}


@pytest.mark.parametrize(
    "classification",
    list(PartyClassification),
)
def test_party_accepts_all_classifications(classification):
    p = _make_party(classification=classification)
    assert p.classification == classification


# ---------------------------------------------------------------------------
# LegalEntity
# ---------------------------------------------------------------------------


def _make_legal_entity(**overrides):
    defaults = dict(
        symbol="MEGACORP",
        name="MegaCorp Energy LLC",
        classification=PartyClassification.SWAP_DEALER,
        lei="529900EXAMPLE000LEI00",
        jurisdiction="US",
        registration_id="NFA-0012345",
        tax_id="12-3456789",
        address="1 Energy Plaza, Houston TX 77002",
    )
    defaults.update(overrides)
    return LegalEntity(**defaults)


def test_legal_entity_creation():
    le = _make_legal_entity()
    assert le.symbol == "MEGACORP"
    assert le.name == "MegaCorp Energy LLC"
    assert le.classification == PartyClassification.SWAP_DEALER
    assert le.lei == "529900EXAMPLE000LEI00"
    assert le.jurisdiction == "US"
    assert le.registration_id == "NFA-0012345"
    assert le.tax_id == "12-3456789"
    assert le.address == "1 Energy Plaza, Houston TX 77002"


def test_legal_entity_inherits_party():
    le = _make_legal_entity()
    assert isinstance(le, Party)


def test_legal_entity_is_frozen():
    le = _make_legal_entity()
    with pytest.raises(FrozenInstanceError):
        le.lei = "CHANGED"


def test_legal_entity_optional_fields_default_none():
    le = LegalEntity(
        symbol="MIN",
        name="Minimal Entity",
        classification=PartyClassification.FINANCIAL_ENTITY,
    )
    assert le.lei is None
    assert le.jurisdiction is None
    assert le.registration_id is None
    assert le.tax_id is None
    assert le.address is None


def test_legal_entity_equality():
    le1 = _make_legal_entity()
    le2 = _make_legal_entity()
    assert le1 == le2


def test_legal_entity_inequality_on_lei():
    le1 = _make_legal_entity(lei="LEI_A")
    le2 = _make_legal_entity(lei="LEI_B")
    assert le1 != le2


def test_legal_entity_is_hashable():
    le = _make_legal_entity()
    assert hash(le) is not None
    assert le in {le}


def test_legal_entity_can_be_used_as_dict_key():
    le = _make_legal_entity()
    d = {le: "value"}
    assert d[le] == "value"
