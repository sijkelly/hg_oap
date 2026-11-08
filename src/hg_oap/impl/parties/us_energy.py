"""
US energy market participant templates and classifications.

Provides predefined :class:`~hg_oap.parties.party.PartyClassification`
constants and factory helpers for creating parties commonly
encountered in US wholesale energy trading:

- **Swap Dealers** — registered with the CFTC under Dodd-Frank.
- **Utilities** — typically non-financial end users hedging load.
- **Producers** — upstream E&P companies hedging production.
- **Financial Entities** — banks, hedge funds, commodity pools.

These templates align with the party fields in
``hgraph_platform_tools``'s static admin counterparty table
(``legal_name``, ``short_name``, ``identifier1``–``identifier4``,
``cleared_otc``).
"""
from dataclasses import dataclass
from typing import Optional

from hg_oap.parties.party import LegalEntity, PartyClassification

__all__ = (
    "SwapDealer",
    "UtilityCounterparty",
    "ProducerCounterparty",
    "FinancialCounterparty",
)


@dataclass(frozen=True, kw_only=True)
class SwapDealer(LegalEntity):
    """
    A CFTC-registered swap dealer.

    Swap dealers have additional regulatory identifiers:

    :param nfa_id: National Futures Association registration ID.
    :param cftc_provisional_id: CFTC provisional swap dealer ID.
    :param classification: Always ``SWAP_DEALER``.
    """

    nfa_id: Optional[str] = None
    cftc_provisional_id: Optional[str] = None
    classification: PartyClassification = PartyClassification.SWAP_DEALER


@dataclass(frozen=True, kw_only=True)
class UtilityCounterparty(LegalEntity):
    """
    An electric or gas utility hedging commercial risk.

    Utilities are typically classified as non-financial end users
    and may qualify for the CFTC end-user clearing exemption.

    :param ferc_id: FERC-assigned utility identifier.
    :param service_territory: Geographic service area
        (e.g. ``"PJM"``, ``"ERCOT"``).
    :param classification: Defaults to ``NON_FINANCIAL_END_USER``.
    """

    ferc_id: Optional[str] = None
    service_territory: Optional[str] = None
    classification: PartyClassification = PartyClassification.NON_FINANCIAL_END_USER


@dataclass(frozen=True, kw_only=True)
class ProducerCounterparty(LegalEntity):
    """
    An upstream energy producer hedging production.

    Natural gas producers, E&P companies, and independent power
    producers typically qualify as non-financial end users.

    :param commodity_focus: Primary commodity produced
        (e.g. ``"Natural Gas"``, ``"Crude Oil"``).
    :param basin: Primary production basin
        (e.g. ``"Permian"``, ``"Appalachia"``, ``"Haynesville"``).
    :param classification: Defaults to ``NON_FINANCIAL_END_USER``.
    """

    commodity_focus: Optional[str] = None
    basin: Optional[str] = None
    classification: PartyClassification = PartyClassification.NON_FINANCIAL_END_USER


@dataclass(frozen=True, kw_only=True)
class FinancialCounterparty(LegalEntity):
    """
    A financial entity (bank, hedge fund, commodity pool).

    Financial entities are subject to mandatory clearing under
    Dodd-Frank for certain standardised swap categories.

    :param entity_subtype: Further classification
        (e.g. ``"Bank"``, ``"Hedge Fund"``, ``"Commodity Pool"``).
    :param classification: Defaults to ``FINANCIAL_ENTITY``.
    """

    entity_subtype: Optional[str] = None
    classification: PartyClassification = PartyClassification.FINANCIAL_ENTITY
