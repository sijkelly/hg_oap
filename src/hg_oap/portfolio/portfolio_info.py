"""
Static metadata types for portfolios and trading books.

Provides :class:`CompoundScalar` types representing the administrative
metadata for portfolios and books as maintained in an external static
data system.  These companion types complement the runtime
:class:`~hg_oap.portfolio.portfolio.Portfolio` and
:class:`~hg_oap.portfolio.portfolio.Book` :class:`TimeSeriesSchema`
types used inside the hgraph reactive engine.

Portfolio Hierarchy
-------------------

Portfolios form a hierarchy:

- A **root portfolio** has no parent (``parent_portfolio_symbol`` is
  ``None``).
- A **child portfolio** references its parent via
  ``parent_portfolio_symbol``.
- A **book** belongs to at most one portfolio via ``portfolio_symbol``.

Portfolio Types
---------------

- **Trading** — primary flow book for active market-making.
- **Hedging** — portfolio of risk-offsetting positions.
- **Proprietary** — firm capital / prop trading.
- **Client** — positions held on behalf of a client.
- **Regulatory** — view constructed for regulatory reporting.

Book Types
----------

- **Trading** — standard trading book.
- **Hedging** — hedging / risk-offset book.
- **Wash** — internal transfer / wash-out book.
- **Transit** — temporary holding book for trade settlement.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional

from hg_oap.utils.exprclass import ExprClass
from hgraph import CompoundScalar

__all__ = (
    "PortfolioType",
    "BookType",
    "PortfolioStatus",
    "PortfolioInfo",
    "BookInfo",
)


class PortfolioType(Enum):
    """Classification of a portfolio by its business purpose."""

    TRADING = "Trading"
    HEDGING = "Hedging"
    PROPRIETARY = "Proprietary"
    CLIENT = "Client"
    REGULATORY = "Regulatory"


class BookType(Enum):
    """Classification of a book by its business purpose."""

    TRADING = "Trading"
    HEDGING = "Hedging"
    WASH = "Wash"
    TRANSIT = "Transit"


class PortfolioStatus(Enum):
    """Lifecycle status of a portfolio or book."""

    ACTIVE = "Active"
    INACTIVE = "Inactive"
    CLOSED = "Closed"


@dataclass(frozen=True, kw_only=True)
class PortfolioInfo(CompoundScalar, ExprClass):
    """
    Static metadata for a portfolio.

    A portfolio collects books and sub-portfolios into a hierarchical
    structure used for P&L reporting, risk aggregation, and regulatory
    views.  This type captures the administrative metadata; the runtime
    position data lives in :class:`~hg_oap.portfolio.portfolio.Portfolio`.

    :param symbol: Short unique identifier (e.g. ``"GAS-TRADING"``).
    :param name: Full display name.
    :param portfolio_type: Business classification.
    :param owner: Responsible desk or individual.
    :param base_currency: Reporting currency code (e.g. ``"USD"``).
    :param legal_entity_symbol: Symbol of the owning legal entity.
    :param status: Lifecycle status.
    :param parent_portfolio_symbol: Parent portfolio symbol for hierarchy
        (``None`` for root portfolios).
    """

    symbol: str
    name: str
    portfolio_type: PortfolioType
    owner: Optional[str] = None
    base_currency: Optional[str] = None
    legal_entity_symbol: Optional[str] = None
    status: PortfolioStatus = PortfolioStatus.ACTIVE
    parent_portfolio_symbol: Optional[str] = None


@dataclass(frozen=True, kw_only=True)
class BookInfo(CompoundScalar, ExprClass):
    """
    Static metadata for a trading book.

    A book contains a unique collection of trades and positions.
    This type captures administrative metadata; the runtime position
    data lives in :class:`~hg_oap.portfolio.portfolio.Book`.

    :param symbol: Short unique identifier (e.g. ``"GAS-BOOK-1"``).
    :param name: Full display name.
    :param book_type: Business classification.
    :param owner: Responsible desk or individual.
    :param base_currency: Reporting currency code (e.g. ``"USD"``).
    :param legal_entity_symbol: Symbol of the owning legal entity.
    :param portfolio_symbol: Parent portfolio this book belongs to.
    :param status: Lifecycle status.
    """

    symbol: str
    name: str
    book_type: BookType
    owner: Optional[str] = None
    base_currency: Optional[str] = None
    legal_entity_symbol: Optional[str] = None
    portfolio_symbol: Optional[str] = None
    status: PortfolioStatus = PortfolioStatus.ACTIVE
