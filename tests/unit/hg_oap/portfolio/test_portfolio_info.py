"""Tests for portfolio and book static metadata types."""

import pytest

from hg_oap.portfolio.portfolio_info import (
    BookInfo,
    BookType,
    PortfolioInfo,
    PortfolioStatus,
    PortfolioType,
)


# ---------------------------------------------------------------------------
# PortfolioType enum
# ---------------------------------------------------------------------------


def test_portfolio_type_count():
    assert len(PortfolioType) == 5


@pytest.mark.parametrize(
    "member, value",
    [
        (PortfolioType.TRADING, "Trading"),
        (PortfolioType.HEDGING, "Hedging"),
        (PortfolioType.PROPRIETARY, "Proprietary"),
        (PortfolioType.CLIENT, "Client"),
        (PortfolioType.REGULATORY, "Regulatory"),
    ],
)
def test_portfolio_type_values(member, value):
    assert member.value == value


# ---------------------------------------------------------------------------
# BookType enum
# ---------------------------------------------------------------------------


def test_book_type_count():
    assert len(BookType) == 4


@pytest.mark.parametrize(
    "member, value",
    [
        (BookType.TRADING, "Trading"),
        (BookType.HEDGING, "Hedging"),
        (BookType.WASH, "Wash"),
        (BookType.TRANSIT, "Transit"),
    ],
)
def test_book_type_values(member, value):
    assert member.value == value


# ---------------------------------------------------------------------------
# PortfolioStatus enum
# ---------------------------------------------------------------------------


def test_portfolio_status_count():
    assert len(PortfolioStatus) == 3


@pytest.mark.parametrize(
    "member, value",
    [
        (PortfolioStatus.ACTIVE, "Active"),
        (PortfolioStatus.INACTIVE, "Inactive"),
        (PortfolioStatus.CLOSED, "Closed"),
    ],
)
def test_portfolio_status_values(member, value):
    assert member.value == value


# ---------------------------------------------------------------------------
# PortfolioInfo
# ---------------------------------------------------------------------------


def test_portfolio_info_creation():
    p = PortfolioInfo(
        symbol="GAS-TRADING",
        name="Gas Trading Portfolio",
        portfolio_type=PortfolioType.TRADING,
        owner="Gas Desk",
        base_currency="USD",
        legal_entity_symbol="HGDEALER",
        status=PortfolioStatus.ACTIVE,
        parent_portfolio_symbol="ENERGY",
    )
    assert p.symbol == "GAS-TRADING"
    assert p.name == "Gas Trading Portfolio"
    assert p.portfolio_type == PortfolioType.TRADING
    assert p.owner == "Gas Desk"
    assert p.base_currency == "USD"
    assert p.legal_entity_symbol == "HGDEALER"
    assert p.status == PortfolioStatus.ACTIVE
    assert p.parent_portfolio_symbol == "ENERGY"


def test_portfolio_info_is_frozen():
    p = PortfolioInfo(
        symbol="GAS-TRADING",
        name="Gas Trading Portfolio",
        portfolio_type=PortfolioType.TRADING,
    )
    with pytest.raises(AttributeError):
        p.symbol = "OTHER"


def test_portfolio_info_optional_fields_default():
    p = PortfolioInfo(
        symbol="MIN",
        name="Minimal Portfolio",
        portfolio_type=PortfolioType.HEDGING,
    )
    assert p.owner is None
    assert p.base_currency is None
    assert p.legal_entity_symbol is None
    assert p.parent_portfolio_symbol is None


def test_portfolio_info_default_status():
    p = PortfolioInfo(
        symbol="GAS",
        name="Gas",
        portfolio_type=PortfolioType.TRADING,
    )
    assert p.status == PortfolioStatus.ACTIVE


def test_portfolio_info_equality():
    kwargs = dict(
        symbol="GAS-TRADING",
        name="Gas Trading Portfolio",
        portfolio_type=PortfolioType.TRADING,
        owner="Gas Desk",
    )
    assert PortfolioInfo(**kwargs) == PortfolioInfo(**kwargs)


def test_portfolio_info_inequality_on_symbol():
    a = PortfolioInfo(symbol="A", name="A", portfolio_type=PortfolioType.TRADING)
    b = PortfolioInfo(symbol="B", name="A", portfolio_type=PortfolioType.TRADING)
    assert a != b


def test_portfolio_info_is_hashable():
    p = PortfolioInfo(
        symbol="GAS-TRADING",
        name="Gas Trading Portfolio",
        portfolio_type=PortfolioType.TRADING,
    )
    assert hash(p) is not None
    assert p in {p}


@pytest.mark.parametrize("ptype", list(PortfolioType))
def test_portfolio_info_accepts_all_types(ptype):
    p = PortfolioInfo(
        symbol=f"PORT-{ptype.name}",
        name=f"Portfolio {ptype.value}",
        portfolio_type=ptype,
    )
    assert p.portfolio_type == ptype


@pytest.mark.parametrize("status", list(PortfolioStatus))
def test_portfolio_info_accepts_all_statuses(status):
    p = PortfolioInfo(
        symbol="GAS",
        name="Gas",
        portfolio_type=PortfolioType.TRADING,
        status=status,
    )
    assert p.status == status


def test_portfolio_info_with_parent():
    p = PortfolioInfo(
        symbol="GAS-TRADING",
        name="Gas Trading Portfolio",
        portfolio_type=PortfolioType.TRADING,
        parent_portfolio_symbol="ENERGY",
    )
    assert p.parent_portfolio_symbol == "ENERGY"


def test_portfolio_info_root_portfolio():
    p = PortfolioInfo(
        symbol="ROOT",
        name="Root Portfolio",
        portfolio_type=PortfolioType.PROPRIETARY,
    )
    assert p.parent_portfolio_symbol is None


# ---------------------------------------------------------------------------
# BookInfo
# ---------------------------------------------------------------------------


def test_book_info_creation():
    b = BookInfo(
        symbol="GAS-BOOK-1",
        name="Gas Trading Book 1",
        book_type=BookType.TRADING,
        owner="Gas Desk",
        base_currency="USD",
        legal_entity_symbol="HGDEALER",
        portfolio_symbol="GAS-TRADING",
        status=PortfolioStatus.ACTIVE,
    )
    assert b.symbol == "GAS-BOOK-1"
    assert b.name == "Gas Trading Book 1"
    assert b.book_type == BookType.TRADING
    assert b.owner == "Gas Desk"
    assert b.base_currency == "USD"
    assert b.legal_entity_symbol == "HGDEALER"
    assert b.portfolio_symbol == "GAS-TRADING"
    assert b.status == PortfolioStatus.ACTIVE


def test_book_info_is_frozen():
    b = BookInfo(
        symbol="GAS-BOOK-1",
        name="Gas Trading Book 1",
        book_type=BookType.TRADING,
    )
    with pytest.raises(AttributeError):
        b.symbol = "OTHER"


def test_book_info_optional_fields_default():
    b = BookInfo(
        symbol="MIN",
        name="Minimal Book",
        book_type=BookType.HEDGING,
    )
    assert b.owner is None
    assert b.base_currency is None
    assert b.legal_entity_symbol is None
    assert b.portfolio_symbol is None


def test_book_info_default_status():
    b = BookInfo(
        symbol="BK",
        name="Book",
        book_type=BookType.TRADING,
    )
    assert b.status == PortfolioStatus.ACTIVE


def test_book_info_equality():
    kwargs = dict(
        symbol="GAS-BOOK-1",
        name="Gas Trading Book 1",
        book_type=BookType.TRADING,
        owner="Gas Desk",
    )
    assert BookInfo(**kwargs) == BookInfo(**kwargs)


def test_book_info_inequality_on_symbol():
    a = BookInfo(symbol="A", name="A", book_type=BookType.TRADING)
    b = BookInfo(symbol="B", name="A", book_type=BookType.TRADING)
    assert a != b


def test_book_info_is_hashable():
    b = BookInfo(
        symbol="GAS-BOOK-1",
        name="Gas Trading Book 1",
        book_type=BookType.TRADING,
    )
    assert hash(b) is not None
    assert b in {b}


@pytest.mark.parametrize("btype", list(BookType))
def test_book_info_accepts_all_types(btype):
    b = BookInfo(
        symbol=f"BOOK-{btype.name}",
        name=f"Book {btype.value}",
        book_type=btype,
    )
    assert b.book_type == btype


@pytest.mark.parametrize("status", list(PortfolioStatus))
def test_book_info_accepts_all_statuses(status):
    b = BookInfo(
        symbol="BK",
        name="Book",
        book_type=BookType.TRADING,
        status=status,
    )
    assert b.status == status


def test_book_info_with_portfolio_symbol():
    b = BookInfo(
        symbol="GAS-BOOK-1",
        name="Gas Trading Book 1",
        book_type=BookType.TRADING,
        portfolio_symbol="GAS-TRADING",
    )
    assert b.portfolio_symbol == "GAS-TRADING"


def test_book_info_can_be_used_as_dict_key():
    b = BookInfo(
        symbol="GAS-BOOK-1",
        name="Gas Trading Book 1",
        book_type=BookType.TRADING,
    )
    d = {b: "value"}
    assert d[b] == "value"
