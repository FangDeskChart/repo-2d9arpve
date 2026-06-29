"""Input validation utility functions."""

import re
from urllib.parse import urlparse


def validate_email(email: str) -> bool:
    """Validate an email address format.

    Checks for basic email format: local@domain.tld
    """
    if not email or not isinstance(email, str):
        return False
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def validate_url(url: str) -> bool:
    """Validate a URL format.

    Checks that the URL has a valid scheme (http/https) and netloc.
    """
    if not url or not isinstance(url, str):
        return False
    try:
        result = urlparse(url)
        return all([result.scheme in ("http", "https"), result.netloc])
    except (ValueError, AttributeError):
        return False


def validate_phone(phone: str, country_code: str = "US") -> bool:
    """Validate a phone number format.

    Supports US and UK formats.
    """
    if not phone or not isinstance(phone, str):
        return False

    cleaned = re.sub(r"[\s\-\(\)\.]", "", phone)

    patterns = {
        "US": r"^(\+?1)?[2-9]\d{2}[2-9]\d{6}$",
        "UK": r"^(\+?44)?[1-9]\d{9,10}$",
    }

    pattern = patterns.get(country_code)
    if not pattern:
        raise ValueError(f"Unsupported country code: {country_code}")

    return bool(re.match(pattern, cleaned))


def validate_password(password: str, min_length: int = 8) -> dict:
    """Validate password strength and return details.

    Returns a dict with 'valid' bool and 'errors' list.
    """
    errors = []

    if len(password) < min_length:
        errors.append(f"Password must be at least {min_length} characters")
    if not re.search(r"[A-Z]", password):
        errors.append("Password must contain at least one uppercase letter")
    if not re.search(r"[a-z]", password):
        errors.append("Password must contain at least one lowercase letter")
    if not re.search(r"\d", password):
        errors.append("Password must contain at least one digit")
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        errors.append("Password must contain at least one special character")

    return {"valid": len(errors) == 0, "errors": errors}


def validate_credit_card(number: str) -> bool:
    """Validate credit card number using Luhn algorithm."""
    if not number or not isinstance(number, str):
        return False

    cleaned = number.replace(" ", "").replace("-", "")
    if not cleaned.isdigit() or len(cleaned) < 13 or len(cleaned) > 19:
        return False

    digits = [int(d) for d in cleaned]
    digits.reverse()

    total = 0
    for i, digit in enumerate(digits):
        if i % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit

    return total % 10 == 0
