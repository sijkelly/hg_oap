"""Tests for the NERC holiday calendar."""
from datetime import date

import pytest

from hg_oap.dates import HolidayCalendar
from hg_oap.impl.dates.nerc_calendar import NercCalendar


@pytest.fixture()
def cal():
    return NercCalendar()


# ---------------------------------------------------------------------------
# Basics
# ---------------------------------------------------------------------------


def test_nerc_calendar_is_holiday_calendar(cal):
    assert isinstance(cal, HolidayCalendar)


def test_nerc_calendar_has_holidays(cal):
    """Calendar should contain a substantial number of holidays."""
    # At least 6 holidays per year × 30+ years
    assert len(cal._holidays) >= 150


# ---------------------------------------------------------------------------
# The six NERC holidays (2026)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "d,name",
    [
        (date(2026, 1, 1), "New Year's Day"),
        (date(2026, 5, 25), "Memorial Day"),
        (date(2026, 7, 3), "Independence Day (observed, Fri)"),
        (date(2026, 9, 7), "Labor Day"),
        (date(2026, 11, 26), "Thanksgiving Day"),
        (date(2026, 12, 25), "Christmas Day"),
    ],
)
def test_nerc_holidays_2026(cal, d, name):
    assert cal.is_holiday(d), f"{name} ({d}) should be a NERC holiday"
    assert not cal.is_business_day(d), f"{name} ({d}) should not be a business day"


# ---------------------------------------------------------------------------
# Non-NERC federal holidays should NOT be holidays
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "d,name",
    [
        (date(2026, 1, 19), "MLK Day"),
        (date(2026, 2, 16), "Presidents' Day"),
        (date(2026, 6, 19), "Juneteenth"),
        (date(2026, 10, 12), "Columbus Day"),
        (date(2026, 11, 11), "Veterans Day"),
    ],
)
def test_non_nerc_federal_holidays_are_business_days(cal, d, name):
    assert not cal.is_holiday(d), f"{name} ({d}) should NOT be a NERC holiday"
    assert cal.is_business_day(d), f"{name} ({d}) should be a business day"


# ---------------------------------------------------------------------------
# Weekends
# ---------------------------------------------------------------------------


def test_saturday_is_not_business_day(cal):
    assert not cal.is_business_day(date(2026, 3, 7))  # Saturday


def test_sunday_is_not_business_day(cal):
    assert not cal.is_business_day(date(2026, 3, 8))  # Sunday


def test_regular_weekday_is_business_day(cal):
    assert cal.is_business_day(date(2026, 3, 9))  # Monday


# ---------------------------------------------------------------------------
# Cross-year spot checks
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "d",
    [
        date(2024, 1, 1),   # New Year's Day 2024
        date(2024, 12, 25), # Christmas 2024
        date(2025, 5, 26),  # Memorial Day 2025
        date(2025, 9, 1),   # Labor Day 2025
        date(2027, 11, 25), # Thanksgiving 2027
    ],
)
def test_nerc_holidays_other_years(cal, d):
    assert cal.is_holiday(d)


# ---------------------------------------------------------------------------
# Business day arithmetic
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "start,days,expected",
    [
        # Skip weekend
        (date(2026, 3, 6), 1, date(2026, 3, 9)),       # Fri → Mon
        # Skip Independence Day (observed Fri Jul 3) + weekend
        (date(2026, 7, 2), 1, date(2026, 7, 6)),       # Thu Jul 2 → Mon Jul 6
        # Skip Thanksgiving (Thu) → Fri
        (date(2026, 11, 25), 1, date(2026, 11, 27)),   # Wed → Fri (Thu is Thanksgiving)
        # Skip Christmas (Fri Dec 25) + weekend → Mon Dec 28
        (date(2026, 12, 24), 1, date(2026, 12, 28)),   # Thu → Mon (Fri is Christmas)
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
    ],
)
def test_sub_business_days(cal, start, days, expected):
    result = cal.sub_business_days(start, days)
    assert result == expected, f"Expected {expected}, got {result}"
