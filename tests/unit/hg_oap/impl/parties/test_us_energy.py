"""Tests for US energy market participant types."""
from dataclasses import FrozenInstanceError

import pytest

from hg_oap.impl.parties.us_energy import (
    FinancialCounterparty,
    ProducerCounterparty,
    SwapDealer,
    UtilityCounterparty,
)
from hg_oap.parties.party import LegalEntity, Party, PartyClassification


# ---------------------------------------------------------------------------
# SwapDealer
# ---------------------------------------------------------------------------


def _make_swap_dealer(**overrides):
    defaults = dict(
        symbol="ACME_SD",
        name="Acme Energy Trading LLC",
        lei="529900ACMESWPDLR0LEI",
        jurisdiction="US",
        registration_id="NFA-0012345",
        nfa_id="0012345",
        cftc_provisional_id="PR-00123",
    )
    defaults.update(overrides)
    return SwapDealer(**defaults)


def test_swap_dealer_creation():
    sd = _make_swap_dealer()
    assert sd.symbol == "ACME_SD"
    assert sd.name == "Acme Energy Trading LLC"
    assert sd.nfa_id == "0012345"
    assert sd.cftc_provisional_id == "PR-00123"


def test_swap_dealer_default_classification():
    sd = _make_swap_dealer()
    assert sd.classification == PartyClassification.SWAP_DEALER


def test_swap_dealer_inherits_legal_entity():
    sd = _make_swap_dealer()
    assert isinstance(sd, LegalEntity)
    assert isinstance(sd, Party)


def test_swap_dealer_has_lei():
    sd = _make_swap_dealer()
    assert sd.lei == "529900ACMESWPDLR0LEI"


def test_swap_dealer_is_frozen():
    sd = _make_swap_dealer()
    with pytest.raises(FrozenInstanceError):
        sd.nfa_id = "CHANGED"


def test_swap_dealer_optional_nfa():
    sd = SwapDealer(
        symbol="MIN",
        name="Minimal Dealer",
    )
    assert sd.nfa_id is None
    assert sd.cftc_provisional_id is None
    assert sd.classification == PartyClassification.SWAP_DEALER


# ---------------------------------------------------------------------------
# UtilityCounterparty
# ---------------------------------------------------------------------------


def _make_utility(**overrides):
    defaults = dict(
        symbol="SUNSTATE",
        name="SunState Electric Co",
        lei="529900SUNSTATEUTL0LEI",
        jurisdiction="US",
        ferc_id="FERC-001234",
        service_territory="PJM",
    )
    defaults.update(overrides)
    return UtilityCounterparty(**defaults)


def test_utility_creation():
    u = _make_utility()
    assert u.symbol == "SUNSTATE"
    assert u.ferc_id == "FERC-001234"
    assert u.service_territory == "PJM"


def test_utility_default_classification():
    u = _make_utility()
    assert u.classification == PartyClassification.NON_FINANCIAL_END_USER


def test_utility_inherits_legal_entity():
    u = _make_utility()
    assert isinstance(u, LegalEntity)
    assert isinstance(u, Party)


def test_utility_is_frozen():
    u = _make_utility()
    with pytest.raises(FrozenInstanceError):
        u.ferc_id = "CHANGED"


def test_utility_optional_fields():
    u = UtilityCounterparty(
        symbol="MIN",
        name="Minimal Utility",
    )
    assert u.ferc_id is None
    assert u.service_territory is None


@pytest.mark.parametrize(
    "territory",
    ["PJM", "ERCOT", "NYISO", "ISO-NE", "MISO", "SPP", "CAISO"],
)
def test_utility_service_territories(territory):
    u = _make_utility(service_territory=territory)
    assert u.service_territory == territory


# ---------------------------------------------------------------------------
# ProducerCounterparty
# ---------------------------------------------------------------------------


def _make_producer(**overrides):
    defaults = dict(
        symbol="GASCO",
        name="GasCo Production LLC",
        lei="529900GASCOPROD00LEI",
        jurisdiction="US",
        commodity_focus="Natural Gas",
        basin="Appalachia",
    )
    defaults.update(overrides)
    return ProducerCounterparty(**defaults)


def test_producer_creation():
    p = _make_producer()
    assert p.symbol == "GASCO"
    assert p.commodity_focus == "Natural Gas"
    assert p.basin == "Appalachia"


def test_producer_default_classification():
    p = _make_producer()
    assert p.classification == PartyClassification.NON_FINANCIAL_END_USER


def test_producer_inherits_legal_entity():
    p = _make_producer()
    assert isinstance(p, LegalEntity)
    assert isinstance(p, Party)


def test_producer_is_frozen():
    p = _make_producer()
    with pytest.raises(FrozenInstanceError):
        p.basin = "CHANGED"


@pytest.mark.parametrize(
    "basin",
    ["Permian", "Appalachia", "Haynesville", "Marcellus", "Eagle Ford"],
)
def test_producer_basins(basin):
    p = _make_producer(basin=basin)
    assert p.basin == basin


@pytest.mark.parametrize(
    "commodity",
    ["Natural Gas", "Crude Oil", "NGL"],
)
def test_producer_commodity_focus(commodity):
    p = _make_producer(commodity_focus=commodity)
    assert p.commodity_focus == commodity


# ---------------------------------------------------------------------------
# FinancialCounterparty
# ---------------------------------------------------------------------------


def _make_financial(**overrides):
    defaults = dict(
        symbol="HEDGECO",
        name="HedgeCo Capital LP",
        lei="529900HEDGECAPFN0LEI",
        jurisdiction="US",
        entity_subtype="Hedge Fund",
    )
    defaults.update(overrides)
    return FinancialCounterparty(**defaults)


def test_financial_creation():
    f = _make_financial()
    assert f.symbol == "HEDGECO"
    assert f.entity_subtype == "Hedge Fund"


def test_financial_default_classification():
    f = _make_financial()
    assert f.classification == PartyClassification.FINANCIAL_ENTITY


def test_financial_inherits_legal_entity():
    f = _make_financial()
    assert isinstance(f, LegalEntity)
    assert isinstance(f, Party)


def test_financial_is_frozen():
    f = _make_financial()
    with pytest.raises(FrozenInstanceError):
        f.entity_subtype = "CHANGED"


@pytest.mark.parametrize(
    "subtype",
    ["Bank", "Hedge Fund", "Commodity Pool", "Insurance Company", "Pension Fund"],
)
def test_financial_subtypes(subtype):
    f = _make_financial(entity_subtype=subtype)
    assert f.entity_subtype == subtype


# ---------------------------------------------------------------------------
# Cross-type comparisons
# ---------------------------------------------------------------------------


def test_different_party_types_are_not_equal():
    """A SwapDealer and a UtilityCounterparty with the same symbol differ."""
    sd = SwapDealer(symbol="X", name="X Corp")
    util = UtilityCounterparty(symbol="X", name="X Corp")
    # They have different classifications by default
    assert sd != util


def test_all_types_are_hashable():
    parties = [
        _make_swap_dealer(),
        _make_utility(),
        _make_producer(),
        _make_financial(),
    ]
    s = set(parties)
    assert len(s) == 4


def test_all_types_inherit_party():
    for p in [
        _make_swap_dealer(),
        _make_utility(),
        _make_producer(),
        _make_financial(),
    ]:
        assert isinstance(p, Party)
        assert isinstance(p, LegalEntity)
