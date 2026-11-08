"""
NERC holiday calendar for US wholesale electricity markets.

The North American Electric Reliability Corporation (NERC) defines
six holidays per year that determine when On-Peak power delivery
does **not** occur.  These holidays are critical for pricing Peak
(5x16) and Off-Peak power products.

NERC Holidays:

1. **New Year's Day** — 1 January (observed Mon if Sun, Fri if Sat).
2. **Memorial Day** — Last Monday in May.
3. **Independence Day** — 4 July (observed Mon if Sun, Fri if Sat).
4. **Labor Day** — First Monday in September.
5. **Thanksgiving Day** — Fourth Thursday in November.
6. **Christmas Day** — 25 December (observed Mon if Sun, Fri if Sat).

Days falling on NERC holidays are excluded from Peak delivery
windows and are treated as Off-Peak for settlement purposes.
"""
from datetime import date

import holidays as _holidays_pkg

from hg_oap.dates import HolidayCalendar

__all__ = ("NercCalendar",)

# The six NERC holiday names as they appear in the ``holidays`` package.
_NERC_HOLIDAY_NAMES = frozenset(
    {
        "New Year's Day",
        "New Year's Day (observed)",
        "Memorial Day",
        "Independence Day",
        "Independence Day (observed)",
        "Labor Day",
        "Thanksgiving Day",
        "Christmas Day",
        "Christmas Day (observed)",
    }
)

# Year range: 1990 through current year + 10 (matching LME convention).
_START_YEAR = 1990
_LOOKAHEAD_YEARS = 10


def _nerc_holiday_dates() -> frozenset[date]:
    """
    Compute the set of all NERC holiday dates from ``_START_YEAR``
    through ``current_year + _LOOKAHEAD_YEARS``.

    Uses the ``holidays`` package for US federal holidays, then
    filters to only the six holidays recognised by NERC.

    :returns: A frozen set of NERC holiday dates.
    """
    end_year = date.today().year + _LOOKAHEAD_YEARS
    us = _holidays_pkg.US(years=list(range(_START_YEAR, end_year + 1)))

    # Filter to weekday-only holidays.  The HolidayCalendar's bisect-based
    # add_business_days counts *all* holidays in the range, so including
    # holidays that fall on weekends would double-count them (weekends are
    # already excluded by the WeekendCalendar).  The observed-date entries
    # (e.g. "Independence Day (observed)") already shift the impact to the
    # nearest weekday.
    return frozenset(
        d for d, name in us.items()
        if name in _NERC_HOLIDAY_NAMES and d.weekday() < 5
    )


class NercCalendar(HolidayCalendar):
    """
    Holiday calendar implementing the six NERC holidays.

    Extends :class:`~hg_oap.dates.calendar.HolidayCalendar` with
    the standard Saturday/Sunday weekends and NERC-defined holidays.

    Usage::

        cal = NercCalendar()
        cal.is_business_day(date(2026, 7, 4))   # False (Independence Day)
        cal.is_business_day(date(2026, 7, 6))   # True  (Monday)
        cal.is_holiday(date(2026, 11, 26))      # True  (Thanksgiving)
        cal.add_business_days(date(2026, 12, 24), 1)  # Skips Christmas
    """

    def __init__(self) -> None:
        super().__init__(holidays=_nerc_holiday_dates())
