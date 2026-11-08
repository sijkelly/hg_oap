"""Tests for the NYMEX / CME Group trading calendar."""
from datetime import date

import pytest

from hg_oap.dates import HolidayCalendar
from hg_oap.impl.dates.nymex_calendar import NymexCalendar


@pytest.fixture()
def cal():
    return NymexCalendar()


# ---------------------------------------------------------------------------
# Basics
# ---------------------------------------------------------------------------


def test_nymex_calendar_is_holiday_calendar(cal):
    assert isinstance(cal, HolidayCalendar)


def test_nymex_calendar_has_holidays(cal):
    """Calendar should contain a substantial number of holidays."""
    # At least 9 holidays per year × 30+ years
    assert len(cal._holidays) >= 250


# ---------------------------------------------------------------------------
# NYMEX exchange holidays (2026)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "d,name",
    [
        (date(2026, 1, 1), "New Year's Day"),
        (date(2026, 1, 19), "MLK Day"),
        (date(2026, 2, 16), "Presidents' Day"),
        (date(2026, 4, 3), "Good Friday"),
        (date(2026, 5, 25), "Memorial Day"),
        (date(2026, 6, 19), "Juneteenth"),
        (date(2026, 9, 7), "Labor Day"),
        (date(2026, 11, 26), "Thanksgiving Day"),
        (date(2026, 12, 25), "Christmas Day"),
    ],
)
def test_nymex_holidays_2026(cal, d, name):
    assert not cal.is_business_day(d), f"{name} ({d}) should not be a trading day"


# ---------------------------------------------------------------------------
# Good Friday — the key difference from plain US federal holidays
# ---------------------------------------------------------------------------


def test_good_friday_2026(cal):
    assert cal.is_holiday(date(2026, 4, 3))


def test_good_friday_2025(cal):
    assert cal.is_holiday(date(2025, 4, 18))


def test_good_friday_2024(cal):
    assert cal.is_holiday(date(2024, 3, 29))


# ---------------------------------------------------------------------------
# Non-exchange holidays should be business days
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "d,name",
    [
        (date(2026, 10, 12), "Columbus Day"),
        (date(2026, 11, 11), "Veterans Day"),
    ],
)
def test_non_exchange_holidays_are_trading_days(cal, d, name):
    assert cal.is_business_day(d), f"{name} ({d}) should be a trading day"


# ---------------------------------------------------------------------------
# Weekends
# ---------------------------------------------------------------------------


def test_saturday_is_not_trading_day(cal):
    assert not cal.is_business_day(date(2026, 3, 7))  # Saturday


def test_sunday_is_not_trading_day(cal):
    assert not cal.is_business_day(date(2026, 3, 8))  # Sunday


def test_regular_weekday_is_trading_day(cal):
    assert cal.is_business_day(date(2026, 3, 9))  # Monday


# ---------------------------------------------------------------------------
# Cross-year spot checks
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "d",
    [
        date(2024, 1, 1),   # New Year's Day 2024
        date(2024, 1, 15),  # MLK Day 2024
        date(2024, 12, 25), # Christmas 2024
        date(2025, 1, 1),   # New Year's Day 2025
        date(2025, 4, 18),  # Good Friday 2025
    ],
)
def test_nymex_holidays_other_years(cal, d):
    assert cal.is_holiday(d)


# ---------------------------------------------------------------------------
# Business day arithmetic
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "start,days,expected",
    [
        # Skip weekend
        (date(2026, 3, 6), 1, date(2026, 3, 9)),       # Fri → Mon
        # Skip Good Friday + weekend
        (date(2026, 4, 2), 1, date(2026, 4, 6)),       # Thu → Mon (Good Fri is holiday)
        # Skip MLK Day (Monday)
        (date(2026, 1, 16), 1, date(2026, 1, 20)),     # Fri → Tue (Mon is MLK)
    ],
)
def test_add_business_days(cal, start, days, expected):
    result = cal.add_business_days(start, days)
    assert result == expected, f"Expected {expected}, got {result}"


@pytest.mark.parametrize(
    "start,days,expected",
    [
        # Skip weekend backwards
        (date(2026, 3, 9), 1, date(2026, 3, 6)),       # Mon → Fri
        # Skip Good Friday backwards
        (date(2026, 4, 6), 1, date(2026, 4, 2)),       # Mon → Thu (Good Fri is holiday)
    ],
)
def test_sub_business_days(cal, start, days, expected):
    result = cal.sub_business_days(start, days)
    assert result == expected, f"Expected {expected}, got {result}"


# ---------------------------------------------------------------------------
# NYMEX is stricter than NERC (more holidays)
# ---------------------------------------------------------------------------


def test_nymex_has_more_holidays_than_nerc():
    from hg_oap.impl.dates.nerc_calendar import NercCalendar

    nerc = NercCalendar()
    nymex = NymexCalendar()

    # NYMEX holidays should be a superset of NERC holidays
    # (NERC has 6 per year, NYMEX has ~10 per year)
    assert len(nymex._holidays) > len(nerc._holidays)

    # Good Friday 2026: NYMEX holiday, NOT NERC holiday
    assert nymex.is_holiday(date(2026, 4, 3))
    assert not nerc.is_holiday(date(2026, 4, 3))

    # MLK Day 2026: NYMEX holiday, NOT NERC holiday
    assert nymex.is_holiday(date(2026, 1, 19))
    assert not nerc.is_holiday(date(2026, 1, 19))
