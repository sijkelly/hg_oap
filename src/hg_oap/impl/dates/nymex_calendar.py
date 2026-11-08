"""
NYMEX / CME Group trading calendar for US energy futures.

Defines the holidays on which NYMEX (New York Mercantile Exchange)
energy futures do not trade.  The NYMEX calendar follows the
standard CME Group exchange holiday schedule, which closely mirrors
NYSE holidays (US federal holidays plus Good Friday).

NYMEX Exchange Holidays:

1. **New Year's Day** — 1 January.
2. **Martin Luther King Jr. Day** — Third Monday in January.
3. **Presidents' Day** — Third Monday in February.
4. **Good Friday** — Friday before Easter Sunday.
5. **Memorial Day** — Last Monday in May.
6. **Juneteenth** — 19 June.
7. **Independence Day** — 4 July.
8. **Labor Day** — First Monday in September.
9. **Thanksgiving Day** — Fourth Thursday in November.
10. **Christmas Day** — 25 December.

These holidays determine last-trading-day and settlement-date
calculations for NYMEX Henry Hub Natural Gas futures, WTI Crude
futures, and other energy contracts.
"""
from datetime import date

import holidays as _holidays_pkg

from hg_oap.dates import HolidayCalendar

__all__ = ("NymexCalendar",)

# Year range consistent with the rest of hg_oap.
_START_YEAR = 1990
_LOOKAHEAD_YEARS = 10


def _nymex_holiday_dates() -> frozenset[date]:
    """
    Compute the set of all NYMEX exchange holidays from ``_START_YEAR``
    through ``current_year + _LOOKAHEAD_YEARS``.

    Uses the ``holidays`` package ``financial_holidays('NYSE')``
    calendar which includes Good Friday and excludes non-exchange
    holidays like Columbus Day and Veterans Day.

    :returns: A frozen set of NYMEX holiday dates.
    """
    end_year = date.today().year + _LOOKAHEAD_YEARS
    nyse = _holidays_pkg.financial_holidays(
        "NYSE",
        years=list(range(_START_YEAR, end_year + 1)),
    )

    return frozenset(nyse.keys())


class NymexCalendar(HolidayCalendar):
    """
    Holiday calendar for NYMEX / CME Group energy futures trading.

    Extends :class:`~hg_oap.dates.calendar.HolidayCalendar` with
    standard Saturday/Sunday weekends and NYMEX exchange holidays.

    Usage::

        cal = NymexCalendar()
        cal.is_business_day(date(2026, 4, 3))   # False (Good Friday)
        cal.is_business_day(date(2026, 7, 4))   # False (Independence Day)
        cal.is_business_day(date(2026, 7, 6))   # True  (Monday)
        cal.add_business_days(date(2026, 12, 24), 1)  # Skips Christmas
    """

    def __init__(self) -> None:
        super().__init__(holidays=_nymex_holiday_dates())
