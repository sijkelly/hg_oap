"""
Unique identifier generation for CFTC swap reporting.

USI (Unique Swap Identifier)
-----------------------------
Format: ``{namespace_prefix}{unique_string}``

- Namespace prefix: LEI of the generating entity (20 chars).
- Unique string: alphanumeric, making the total at most 52 chars.
- The namespace prefix is the LEI of the reporting counterparty
  (or the SD generating the USI on behalf of both parties).

UTI (Unique Transaction Identifier)
------------------------------------
Identical format to USI under CFTC rules.  The UTI is the
globally harmonised equivalent (ISO 23897).

UPI (Unique Product Identifier)
-------------------------------
ISO 4914 product taxonomy code assigned by the ANNA Derivatives
Service Bureau (DSB).  For commodity swaps, the UPI encodes the
asset class, sub-asset class, underlying reference, settlement type,
and other product-level attributes.

This module provides generation functions; the actual UPI code
lookup for specific US energy products is in
``hg_oap.impl.regulatory.us_energy_upi``.
"""
import re
import secrets
import string

from typing import Optional

__all__ = (
    "generate_usi",
    "generate_uti",
    "validate_usi_format",
)

_USI_MAX_LENGTH = 52
_LEI_LENGTH = 20
_DEFAULT_SUFFIX_LENGTH = 32
_USI_CHARS = string.ascii_uppercase + string.digits
_LEI_PATTERN = re.compile(r"^[A-Z0-9]{20}$")
_USI_PATTERN = re.compile(r"^[A-Z0-9]{21,52}$")


def generate_usi(lei: str, *, unique_suffix: Optional[str] = None) -> str:
    """
    Generate a Unique Swap Identifier (USI).

    The USI consists of the generating entity's LEI (20 characters)
    followed by a unique alphanumeric suffix, with a combined maximum
    length of 52 characters.

    :param lei: ISO 17442 LEI of the generating entity (20 chars,
        uppercase alphanumeric).
    :param unique_suffix: Optional pre-determined unique suffix.
        If ``None``, a cryptographically random 32-character
        uppercase alphanumeric string is generated.
    :returns: A USI string of at most 52 characters.
    :raises ValueError: If LEI is not exactly 20 uppercase alphanumeric
        characters, or if the resulting USI would exceed 52 characters.
    """
    if not _LEI_PATTERN.match(lei):
        raise ValueError(f"LEI must be exactly 20 uppercase alphanumeric characters, got: {lei!r}")

    if unique_suffix is None:
        unique_suffix = "".join(secrets.choice(_USI_CHARS) for _ in range(_DEFAULT_SUFFIX_LENGTH))

    usi = lei + unique_suffix

    if len(usi) > _USI_MAX_LENGTH:
        raise ValueError(f"USI exceeds maximum length of {_USI_MAX_LENGTH}: got {len(usi)} characters")
    if len(unique_suffix) == 0:
        raise ValueError("USI unique suffix must not be empty")

    return usi


def generate_uti(lei: str, *, unique_suffix: Optional[str] = None) -> str:
    """
    Generate a Unique Transaction Identifier (UTI).

    Under CFTC rules, UTI format is identical to USI.

    :param lei: ISO 17442 LEI of the generating entity.
    :param unique_suffix: Optional pre-determined unique suffix.
    :returns: A UTI string of at most 52 characters.
    :raises ValueError: If LEI format is invalid or result exceeds 52 chars.
    """
    return generate_usi(lei, unique_suffix=unique_suffix)


def validate_usi_format(usi: str) -> bool:
    """
    Validate that a USI/UTI conforms to the CFTC format requirements.

    Requirements:

    - Total length between 21 and 52 characters (inclusive).
    - All characters are uppercase alphanumeric (A-Z, 0-9).
    - First 20 characters form a valid LEI prefix.

    :param usi: The identifier string to validate.
    :returns: ``True`` if the format is valid, ``False`` otherwise.
    """
    return bool(_USI_PATTERN.match(usi))
