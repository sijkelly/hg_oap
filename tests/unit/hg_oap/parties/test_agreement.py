"""Tests for the master agreement model."""
from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from hg_oap.parties.agreement import MasterAgreement, MasterAgreementType


# ---------------------------------------------------------------------------
# MasterAgreementType enum
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "member,value",
    [
        (MasterAgreementType.ISDA, "ISDA"),
        (MasterAgreementType.NAESB, "NAESB"),
        (MasterAgreementType.EEI, "EEI"),
    ],
)
def test_agreement_type_values(member, value):
    assert member.value == value


def test_agreement_type_count():
    assert len(MasterAgreementType) == 3


# ---------------------------------------------------------------------------
# MasterAgreement
# ---------------------------------------------------------------------------


def _make_isda(**overrides):
    defaults = dict(
        agreement_type=MasterAgreementType.ISDA,
        agreement_date=date(2020, 6, 15),
        version="2002",
        credit_support_annex=True,
        threshold_amount=10_000_000.0,
        governing_law="New York",
    )
    defaults.update(overrides)
    return MasterAgreement(**defaults)


def _make_naesb(**overrides):
    defaults = dict(
        agreement_type=MasterAgreementType.NAESB,
        agreement_date=date(2019, 3, 1),
        version="2006",
        governing_law="New York",
    )
    defaults.update(overrides)
    return MasterAgreement(**defaults)


def test_isda_creation():
    ma = _make_isda()
    assert ma.agreement_type == MasterAgreementType.ISDA
    assert ma.agreement_date == date(2020, 6, 15)
    assert ma.version == "2002"
    assert ma.credit_support_annex is True
    assert ma.threshold_amount == 10_000_000.0
    assert ma.governing_law == "New York"


def test_naesb_creation():
    ma = _make_naesb()
    assert ma.agreement_type == MasterAgreementType.NAESB
    assert ma.agreement_date == date(2019, 3, 1)
    assert ma.version == "2006"
    assert ma.credit_support_annex is False
    assert ma.threshold_amount is None
    assert ma.governing_law == "New York"


def test_eei_creation():
    ma = MasterAgreement(
        agreement_type=MasterAgreementType.EEI,
        version="2.1",
        governing_law="New York",
    )
    assert ma.agreement_type == MasterAgreementType.EEI
    assert ma.version == "2.1"


def test_agreement_is_frozen():
    ma = _make_isda()
    with pytest.raises(FrozenInstanceError):
        ma.version = "2006"


def test_agreement_optional_fields_default():
    ma = MasterAgreement(agreement_type=MasterAgreementType.ISDA)
    assert ma.agreement_date is None
    assert ma.version is None
    assert ma.credit_support_annex is False
    assert ma.threshold_amount is None
    assert ma.governing_law is None


def test_agreement_equality():
    ma1 = _make_isda()
    ma2 = _make_isda()
    assert ma1 == ma2


def test_agreement_inequality_on_type():
    isda = _make_isda()
    naesb = _make_naesb()
    assert isda != naesb


def test_agreement_is_hashable():
    ma = _make_isda()
    assert hash(ma) is not None
    assert ma in {ma}


def test_agreement_with_csa_vs_without():
    with_csa = _make_isda(credit_support_annex=True)
    without_csa = _make_isda(credit_support_annex=False)
    assert with_csa != without_csa
    assert with_csa.credit_support_annex is True
    assert without_csa.credit_support_annex is False


@pytest.mark.parametrize("agreement_type", list(MasterAgreementType))
def test_agreement_accepts_all_types(agreement_type):
    ma = MasterAgreement(agreement_type=agreement_type)
    assert ma.agreement_type == agreement_type
