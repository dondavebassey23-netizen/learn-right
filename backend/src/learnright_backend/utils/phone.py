"""
Phone number utilities for LearnRight.

Handles validation and normalization of phone numbers,
with strong support for Nigerian numbers.
"""

import re
from typing import Optional


def normalize_phone_number(phone: str) -> str:
    """
    Clean and normalize a phone number.
    Removes spaces, dashes, parentheses, and leading zeros where appropriate.
    """
    if not phone:
        return ""

    # Keep only digits and the leading +
    cleaned = re.sub(r"[^\d+]", "", phone.strip())

    # Convert Nigerian local format (0803...) to international (+234803...)
    if cleaned.startswith("0") and len(cleaned) == 11:
        cleaned = "+234" + cleaned[1:]

    # Convert 234... to +234...
    if cleaned.startswith("234") and not cleaned.startswith("+"):
        cleaned = "+" + cleaned

    return cleaned


def is_valid_phone_number(phone: str) -> bool:
    """
    Validate a phone number.

    Rules:
    - Must contain mostly digits
    - After normalization, should be between 10 and 15 digits
    - Supports Nigerian numbers (local & international format)
    - Rejects obviously fake numbers
    """
    if not phone or not isinstance(phone, str):
        return False

    normalized = normalize_phone_number(phone)

    # Must start with + or a digit
    if not normalized or not (normalized.startswith("+") or normalized[0].isdigit()):
        return False

    # Extract only digits for length check
    digits = re.sub(r"\D", "", normalized)

    # Valid international numbers are usually 10–15 digits
    if not (10 <= len(digits) <= 15):
        return False

    # Reject numbers that are all the same digit (e.g. 0000000000)
    if len(set(digits)) == 1:
        return False

    # Basic Nigerian mobile check (optional but useful)
    # Nigerian mobile numbers after removing country code start with 70, 80, 81, 90, 91, etc.
    if normalized.startswith("+234"):
        local_part = digits[3:]  # remove 234
        if len(local_part) != 10:
            return False
        if not local_part.startswith(("70", "80", "81", "90", "91", "70", "71", "80", "81", "90", "91", "70")):
            # Still allow it, just log if needed. We keep it flexible.
            pass

    return True


def validate_and_normalize_phone(phone: str) -> str:
    """
    Validate a phone number and return the normalized version.
    Raises ValueError if invalid.
    """
    if not is_valid_phone_number(phone):
        raise ValueError(
            "Invalid phone number. Please use a valid format "
            "(e.g. 08012345678 or +2348012345678)"
        )

    return normalize_phone_number(phone)