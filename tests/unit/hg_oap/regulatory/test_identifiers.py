"""Tests for USI/UTI generation and format validation."""
import pytest

from hg_oap.regulatory.identifiers import (
    generate_usi,
    generate_uti,
    validate_usi_format,
)

_VALID_LEI = "ABCDEFGHIJ1234567890"


# ===========================================================================
# generate_usi
# ===========================================================================


def test_generate_usi_format():
    usi = generate_usi(_VALID_LEI)
    assert usi.startswith(_VALID_LEI)
    assert 21 <= len(usi) <= 52


def test_generate_usi_all_alphanumeric():
    usi = generate_usi(_VALID_LEI)
    assert usi.isalnum()
    assert usi == usi.upper()


def test_generate_usi_with_explicit_suffix():
    suffix = "TRADE20260105001"
    usi = generate_usi(_VALID_LEI, unique_suffix=suffix)
    assert usi == _VALID_LEI + suffix


def test_generate_usi_uniqueness():
    usi_1 = generate_usi(_VALID_LEI)
    usi_2 = generate_usi(_VALID_LEI)
    assert usi_1 != usi_2


def test_generate_usi_default_suffix_length():
    usi = generate_usi(_VALID_LEI)
    suffix = usi[20:]
    assert len(suffix) == 32


def test_generate_usi_max_length_respected():
    # Max suffix length: 52 - 20 = 32
    suffix = "A" * 32
    usi = generate_usi(_VALID_LEI, unique_suffix=suffix)
    assert len(usi) == 52


def test_generate_usi_invalid_lei_too_short():
    with pytest.raises(ValueError, match="20 uppercase alphanumeric"):
        generate_usi("TOOSHORT")


def test_generate_usi_invalid_lei_too_long():
    with pytest.raises(ValueError, match="20 uppercase alphanumeric"):
        generate_usi("A" * 25)


def test_generate_usi_invalid_lei_lowercase():
    with pytest.raises(ValueError, match="20 uppercase alphanumeric"):
        generate_usi("abcdefghij1234567890")


def test_generate_usi_invalid_lei_special_chars():
    with pytest.raises(ValueError, match="20 uppercase alphanumeric"):
        generate_usi("ABCDEFGHIJ12345678-!")


def test_generate_usi_suffix_exceeds_max():
    suffix = "A" * 33  # 20 + 33 = 53 > 52
    with pytest.raises(ValueError, match="exceeds maximum length"):
        generate_usi(_VALID_LEI, unique_suffix=suffix)


def test_generate_usi_empty_suffix():
    with pytest.raises(ValueError, match="must not be empty"):
        generate_usi(_VALID_LEI, unique_suffix="")


# ===========================================================================
# generate_uti
# ===========================================================================


def test_generate_uti_format():
    uti = generate_uti(_VALID_LEI)
    assert uti.startswith(_VALID_LEI)
    assert 21 <= len(uti) <= 52


def test_generate_uti_with_explicit_suffix():
    suffix = "UTI20260105001"
    uti = generate_uti(_VALID_LEI, unique_suffix=suffix)
    assert uti == _VALID_LEI + suffix


def test_generate_uti_same_format_as_usi():
    suffix = "SAME_SUFFIX_1234"
    usi = generate_usi(_VALID_LEI, unique_suffix=suffix)
    uti = generate_uti(_VALID_LEI, unique_suffix=suffix)
    assert usi == uti


# ===========================================================================
# validate_usi_format
# ===========================================================================


@pytest.mark.parametrize(
    "usi",
    [
        "ABCDEFGHIJ1234567890X",  # minimum length (21)
        "ABCDEFGHIJ1234567890" + "A" * 32,  # maximum length (52)
        "12345678901234567890ABCDEF",  # all digits LEI prefix
    ],
)
def test_validate_usi_format_valid(usi):
    assert validate_usi_format(usi) is True


@pytest.mark.parametrize(
    "usi",
    [
        "",  # empty
        "SHORT",  # too short
        "ABCDEFGHIJ1234567890",  # exactly 20 (no suffix)
        "ABCDEFGHIJ1234567890" + "A" * 33,  # too long (53)
        "abcdefghij1234567890X",  # lowercase
        "ABCDEFGHIJ12345678-0X",  # special characters
    ],
)
def test_validate_usi_format_invalid(usi):
    assert validate_usi_format(usi) is False
