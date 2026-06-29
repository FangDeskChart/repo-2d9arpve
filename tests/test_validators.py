"""Tests for validator utilities."""

import pytest

from src.utils.validators import (
    validate_credit_card,
    validate_email,
    validate_password,
    validate_phone,
    validate_url,
)


class TestValidateEmail:
    def test_valid_email(self):
        assert validate_email("user@example.com") is True

    def test_valid_with_dots(self):
        assert validate_email("first.last@example.com") is True

    def test_valid_with_plus(self):
        assert validate_email("user+tag@example.com") is True

    def test_valid_subdomain(self):
        assert validate_email("user@sub.example.com") is True

    def test_invalid_no_at(self):
        assert validate_email("userexample.com") is False

    def test_invalid_no_domain(self):
        assert validate_email("user@") is False

    def test_invalid_no_tld(self):
        assert validate_email("user@example") is False

    def test_empty_string(self):
        assert validate_email("") is False

    def test_none_input(self):
        assert validate_email(None) is False

    def test_non_string(self):
        assert validate_email(123) is False


class TestValidateUrl:
    def test_valid_http(self):
        assert validate_url("http://example.com") is True

    def test_valid_https(self):
        assert validate_url("https://example.com") is True

    def test_valid_with_path(self):
        assert validate_url("https://example.com/path/to/page") is True

    def test_valid_with_query(self):
        assert validate_url("https://example.com?q=search") is True

    def test_invalid_no_scheme(self):
        assert validate_url("example.com") is False

    def test_invalid_ftp_scheme(self):
        assert validate_url("ftp://example.com") is False

    def test_non_string_type(self):
        assert validate_url(12345) is False

    def test_invalid_no_netloc(self):
        assert validate_url("http://") is False

    def test_empty_string(self):
        assert validate_url("") is False

    def test_none_input(self):
        assert validate_url(None) is False

    def test_non_string(self):
        assert validate_url(42) is False


class TestValidatePhone:
    def test_valid_us_10_digit(self):
        assert validate_phone("2125551234") is True

    def test_valid_us_with_country_code(self):
        assert validate_phone("+12125551234") is True

    def test_valid_us_with_formatting(self):
        assert validate_phone("(212) 555-1234") is True

    def test_valid_us_with_dots(self):
        assert validate_phone("212.555.1234") is True

    def test_valid_uk(self):
        assert validate_phone("+447911123456", country_code="UK") is True

    def test_valid_uk_without_plus(self):
        assert validate_phone("447911123456", country_code="UK") is True

    def test_invalid_too_short(self):
        assert validate_phone("12345") is False

    def test_invalid_empty(self):
        assert validate_phone("") is False

    def test_invalid_none(self):
        assert validate_phone(None) is False

    def test_unsupported_country_raises(self):
        with pytest.raises(ValueError, match="Unsupported country code"):
            validate_phone("1234567890", country_code="XX")


class TestValidatePassword:
    def test_strong_password(self):
        result = validate_password("Str0ng!Pass")
        assert result["valid"] is True
        assert result["errors"] == []

    def test_too_short(self):
        result = validate_password("Ab1!")
        assert result["valid"] is False
        assert any("at least 8" in e for e in result["errors"])

    def test_no_uppercase(self):
        result = validate_password("lowercase1!")
        assert result["valid"] is False
        assert any("uppercase" in e for e in result["errors"])

    def test_no_lowercase(self):
        result = validate_password("UPPERCASE1!")
        assert result["valid"] is False
        assert any("lowercase" in e for e in result["errors"])

    def test_no_digit(self):
        result = validate_password("NoDigits!!")
        assert result["valid"] is False
        assert any("digit" in e for e in result["errors"])

    def test_no_special(self):
        result = validate_password("NoSpecial1")
        assert result["valid"] is False
        assert any("special" in e for e in result["errors"])

    def test_custom_min_length(self):
        result = validate_password("Ab1!cdef", min_length=12)
        assert result["valid"] is False
        assert any("at least 12" in e for e in result["errors"])

    def test_all_requirements_met_custom_length(self):
        result = validate_password("Abcdef1!ghij", min_length=12)
        assert result["valid"] is True


class TestValidateCreditCard:
    def test_valid_visa(self):
        assert validate_credit_card("4111111111111111") is True

    def test_valid_with_spaces(self):
        assert validate_credit_card("4111 1111 1111 1111") is True

    def test_valid_with_dashes(self):
        assert validate_credit_card("4111-1111-1111-1111") is True

    def test_invalid_number(self):
        assert validate_credit_card("4111111111111112") is False

    def test_too_short(self):
        assert validate_credit_card("411111") is False

    def test_too_long(self):
        assert validate_credit_card("41111111111111111111") is False

    def test_non_numeric(self):
        assert validate_credit_card("abcd1234efgh5678") is False

    def test_valid_mastercard(self):
        # Mastercard number with digits that double to > 9
        assert validate_credit_card("5500000000000004") is True

    def test_empty(self):
        assert validate_credit_card("") is False

    def test_none(self):
        assert validate_credit_card(None) is False
