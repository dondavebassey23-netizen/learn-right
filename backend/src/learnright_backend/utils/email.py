"""
Email validation utilities.
"""

import re
from typing import Set

# Common disposable / temporary email domains
DISPOSABLE_DOMAINS: Set[str] = {
    "mailinator.com",
    "guerrillamail.com",
    "guerrillamail.org",
    "tempmail.com",
    "temp-mail.org",
    "10minutemail.com",
    "throwaway.email",
    "yopmail.com",
    "trashmail.com",
    "getnada.com",
    "fakeinbox.com",
    "sharklasers.com",
    "maildrop.cc",
    "dispostable.com",
}


def normalize_email(email: str) -> str:
    return email.strip().lower()


def is_valid_email_format(email: str) -> bool:
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email.strip()))


def is_disposable_email(email: str) -> bool:
    domain = normalize_email(email).split("@")[-1]
    return domain in DISPOSABLE_DOMAINS


def validate_email_for_signup(email: str) -> str:
    """
    Validate and normalize email for signup.
    Raises ValueError if invalid or disposable.
    """
    email = normalize_email(email)

    if not is_valid_email_format(email):
        raise ValueError("Invalid email format")

    if is_disposable_email(email):
        raise ValueError(
            "Disposable or temporary email addresses are not allowed. "
            "Please use a permanent email."
        )

    return email