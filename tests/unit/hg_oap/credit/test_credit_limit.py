"""Tests for credit limit and utilization domain types."""

from datetime import date

import pytest

from hg_oap.credit.credit_limit import (
    CreditLimit,
    CreditLimitType,
    CreditStatus,
    CreditUtilization,
)


# ---------------------------------------------------------------------------
# CreditLimitType enum
# ---------------------------------------------------------------------------


def test_credit_limit_type_count():
    assert len(CreditLimitType) == 5


@pytest.mark.parametrize(
    "member, value",
    [
        (CreditLimitType.BILATERAL, "Bilateral"),
        (CreditLimitType.CLEARED, "Cleared"),
        (CreditLimitType.TOTAL, "Total"),
        (CreditLimitType.INTRADAY, "Intraday"),
        (CreditLimitType.SETTLEMENT, "Settlement"),
    ],
)
def test_credit_limit_type_values(member, value):
    assert member.value == value


# ---------------------------------------------------------------------------
# CreditStatus enum
# ---------------------------------------------------------------------------


def test_credit_status_count():
    assert len(CreditStatus) == 4


@pytest.mark.parametrize(
    "member, value",
    [
        (CreditStatus.ACTIVE, "Active"),
        (CreditStatus.SUSPENDED, "Suspended"),
        (CreditStatus.BREACH, "Breach"),
        (CreditStatus.EXPIRED, "Expired"),
    ],
)
def test_credit_status_values(member, value):
    assert member.value == value


# ---------------------------------------------------------------------------
# CreditLimit
# ---------------------------------------------------------------------------


def test_credit_limit_creation():
    cl = CreditLimit(
        counterparty_symbol="ACME",
        limit_type=CreditLimitType.BILATERAL,
        limit_amount=50_000_000.0,
        limit_currency="USD",
        effective_date=date(2025, 1, 1),
        expiry_date=date(2026, 1, 1),
        status=CreditStatus.ACTIVE,
        approved_by="Credit Committee",
        last_review_date=date(2025, 6, 15),
    )
    assert cl.counterparty_symbol == "ACME"
    assert cl.limit_type == CreditLimitType.BILATERAL
    assert cl.limit_amount == 50_000_000.0
    assert cl.limit_currency == "USD"
    assert cl.effective_date == date(2025, 1, 1)
    assert cl.expiry_date == date(2026, 1, 1)
    assert cl.status == CreditStatus.ACTIVE
    assert cl.approved_by == "Credit Committee"
    assert cl.last_review_date == date(2025, 6, 15)


def test_credit_limit_is_frozen():
    cl = CreditLimit(
        counterparty_symbol="ACME",
        limit_type=CreditLimitType.BILATERAL,
        limit_amount=50_000_000.0,
    )
    with pytest.raises(AttributeError):
        cl.limit_amount = 100_000_000.0


def test_credit_limit_defaults():
    cl = CreditLimit(
        counterparty_symbol="ACME",
        limit_type=CreditLimitType.BILATERAL,
        limit_amount=50_000_000.0,
    )
    assert cl.limit_currency == "USD"
    assert cl.effective_date is None
    assert cl.expiry_date is None
    assert cl.status == CreditStatus.ACTIVE
    assert cl.approved_by is None
    assert cl.last_review_date is None


def test_credit_limit_equality():
    kwargs = dict(
        counterparty_symbol="ACME",
        limit_type=CreditLimitType.BILATERAL,
        limit_amount=50_000_000.0,
    )
    assert CreditLimit(**kwargs) == CreditLimit(**kwargs)


def test_credit_limit_inequality():
    a = CreditLimit(counterparty_symbol="ACME", limit_type=CreditLimitType.BILATERAL, limit_amount=50_000_000.0)
    b = CreditLimit(counterparty_symbol="ACME", limit_type=CreditLimitType.CLEARED, limit_amount=50_000_000.0)
    assert a != b


def test_credit_limit_is_hashable():
    cl = CreditLimit(
        counterparty_symbol="ACME",
        limit_type=CreditLimitType.BILATERAL,
        limit_amount=50_000_000.0,
    )
    assert hash(cl) is not None
    assert cl in {cl}


@pytest.mark.parametrize("ltype", list(CreditLimitType))
def test_credit_limit_accepts_all_types(ltype):
    cl = CreditLimit(
        counterparty_symbol="ACME",
        limit_type=ltype,
        limit_amount=10_000_000.0,
    )
    assert cl.limit_type == ltype


@pytest.mark.parametrize("status", list(CreditStatus))
def test_credit_limit_accepts_all_statuses(status):
    cl = CreditLimit(
        counterparty_symbol="ACME",
        limit_type=CreditLimitType.BILATERAL,
        limit_amount=10_000_000.0,
        status=status,
    )
    assert cl.status == status


def test_credit_limit_with_dates():
    cl = CreditLimit(
        counterparty_symbol="ACME",
        limit_type=CreditLimitType.TOTAL,
        limit_amount=100_000_000.0,
        effective_date=date(2025, 1, 1),
        expiry_date=date(2025, 12, 31),
        last_review_date=date(2025, 6, 1),
    )
    assert cl.effective_date == date(2025, 1, 1)
    assert cl.expiry_date == date(2025, 12, 31)
    assert cl.last_review_date == date(2025, 6, 1)


def test_credit_limit_non_usd_currency():
    cl = CreditLimit(
        counterparty_symbol="EURO-CORP",
        limit_type=CreditLimitType.BILATERAL,
        limit_amount=25_000_000.0,
        limit_currency="EUR",
    )
    assert cl.limit_currency == "EUR"


# ---------------------------------------------------------------------------
# CreditUtilization
# ---------------------------------------------------------------------------


def test_credit_utilization_creation():
    cu = CreditUtilization(
        counterparty_symbol="ACME",
        utilized_amount=15_000_000.0,
        utilization_currency="USD",
        limit_amount=50_000_000.0,
        available_amount=35_000_000.0,
        utilization_percentage=30.0,
        as_of_timestamp="2025-07-01T14:30:00+00:00",
    )
    assert cu.counterparty_symbol == "ACME"
    assert cu.utilized_amount == 15_000_000.0
    assert cu.utilization_currency == "USD"
    assert cu.limit_amount == 50_000_000.0
    assert cu.available_amount == 35_000_000.0
    assert cu.utilization_percentage == 30.0
    assert cu.as_of_timestamp == "2025-07-01T14:30:00+00:00"


def test_credit_utilization_is_frozen():
    cu = CreditUtilization(
        counterparty_symbol="ACME",
        utilized_amount=15_000_000.0,
    )
    with pytest.raises(AttributeError):
        cu.utilized_amount = 20_000_000.0


def test_credit_utilization_defaults():
    cu = CreditUtilization(
        counterparty_symbol="ACME",
        utilized_amount=0.0,
    )
    assert cu.utilization_currency == "USD"
    assert cu.limit_amount == 0.0
    assert cu.available_amount == 0.0
    assert cu.utilization_percentage == 0.0
    assert cu.as_of_timestamp is None


def test_credit_utilization_equality():
    kwargs = dict(
        counterparty_symbol="ACME",
        utilized_amount=15_000_000.0,
        limit_amount=50_000_000.0,
    )
    assert CreditUtilization(**kwargs) == CreditUtilization(**kwargs)


def test_credit_utilization_is_hashable():
    cu = CreditUtilization(
        counterparty_symbol="ACME",
        utilized_amount=15_000_000.0,
    )
    assert hash(cu) is not None
    assert cu in {cu}


def test_credit_utilization_zero_usage():
    cu = CreditUtilization(
        counterparty_symbol="NEWCO",
        utilized_amount=0.0,
        limit_amount=10_000_000.0,
        available_amount=10_000_000.0,
        utilization_percentage=0.0,
    )
    assert cu.utilized_amount == 0.0
    assert cu.available_amount == 10_000_000.0


def test_credit_utilization_full_usage():
    cu = CreditUtilization(
        counterparty_symbol="MAXED",
        utilized_amount=50_000_000.0,
        limit_amount=50_000_000.0,
        available_amount=0.0,
        utilization_percentage=100.0,
    )
    assert cu.utilization_percentage == 100.0
    assert cu.available_amount == 0.0


def test_credit_utilization_can_be_used_as_dict_key():
    cu = CreditUtilization(
        counterparty_symbol="ACME",
        utilized_amount=15_000_000.0,
    )
    d = {cu: "value"}
    assert d[cu] == "value"
