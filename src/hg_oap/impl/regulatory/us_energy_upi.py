"""
UPI classification for US power and gas commodity swaps.

The Unique Product Identifier (UPI) under ISO 4914 is assigned
by the ANNA Derivatives Service Bureau (DSB).  For commodity
swaps, the UPI encodes:

- Asset class: Commodity
- Sub-asset class: Energy
- Underlying reference: e.g. Natural Gas Henry Hub, PJM Western Hub
- Settlement type: Financial / Physical
- Delivery profile: (for power) Peak / Off-Peak / ATC

This module provides a lookup function that maps hg_oap asset
and instrument types to UPI reference strings.  In production,
these would be looked up from the DSB API; here we provide
a deterministic classification based on the instrument's
underlying asset and settlement method.
"""
from hg_oap.instruments.swap import BasisSwap, FixedFloatSwap, Swap, SwapSettlementMethod

__all__ = (
    "UPI_COMMODITY_SWAP_PREFIX",
    "classify_energy_swap_upi",
)

UPI_COMMODITY_SWAP_PREFIX = "QC"


def _settlement_code(swap: Swap) -> str:
    """Return a short code for the settlement method."""
    if swap.settlement_method == SwapSettlementMethod.PHYSICAL:
        return "PH"
    return "FI"


def _index_symbol(swap: Swap) -> str:
    """Extract the primary floating index symbol from the swap."""
    if isinstance(swap, FixedFloatSwap):
        return swap.floating_leg.index.symbol
    if isinstance(swap, BasisSwap):
        return swap.leg_a.index.symbol
    return "UNKNOWN"


def _swap_type_code(swap: Swap) -> str:
    """Return a short code for the swap structure."""
    if isinstance(swap, FixedFloatSwap):
        return "FXFL"
    if isinstance(swap, BasisSwap):
        return "BSIS"
    return "SWAP"


def classify_energy_swap_upi(swap: Swap) -> str:
    """
    Classify a US energy swap to a UPI reference string.

    Constructs a deterministic UPI reference based on the swap
    structure, underlying asset (derived from floating index
    symbol), and settlement method.

    In production, this would query the ANNA DSB.  The format
    here is: ``QC{swap_type}_{index_symbol}_{settlement}``.

    :param swap: The swap instrument to classify.
    :returns: A UPI reference string.

    Examples::

        >>> # FixedFloat swap on Henry Hub, financial settlement
        >>> classify_energy_swap_upi(hh_swap)
        'QCFXFL_NATURAL_GAS-HENRY_HUB_FI'

        >>> # Basis swap, financial settlement
        >>> classify_energy_swap_upi(basis_swap)
        'QCBSIS_NATURAL_GAS-HENRY_HUB_FI'
    """
    swap_code = _swap_type_code(swap)
    index_sym = _index_symbol(swap)
    settle = _settlement_code(swap)
    return f"{UPI_COMMODITY_SWAP_PREFIX}{swap_code}_{index_sym}_{settle}"
