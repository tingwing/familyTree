"""
Data validation utilities
"""

import structlog
import re
from typing import Optional, List
from email_validator import validate_email, EmailNotValidError

logger = structlog.get_logger(__name__)


def validate_email(email: str) -> tuple[bool, Optional[str]]:
    """
    Validate email address format.

    Args:
        email: Email address to validate

    Returns:
        tuple[bool, Optional[str]]: (is_valid, error_message)
    """
    try:
        validate_email(email)
        return True, None
    except EmailNotValidError as e:
        return False, f"Invalid email address: {e}"


def validate_password(password: str) -> tuple[bool, Optional[str]]:
    """
    Validate password strength.

    Args:
        password: Password to validate

    Returns:
        tuple[bool, Optional[str]]: (is_valid, error_message)
    """
    # Minimum length
    MIN_PASSWORD_LENGTH = 8
    if len(password) < MIN_PASSWORD_LENGTH:
        return False, f"Password must be at least {MIN_PASSWORD_LENGTH} characters"

    # Complexity checks
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password)

    # Require at least 3 of 4 character types
    complexity_score = sum([has_upper, has_lower, has_digit, has_special])
    if complexity_score < 3:
        return False, "Password must contain uppercase, lowercase, numbers, and special characters"

    return True, None


def validate_phone(phone: str) -> tuple[bool, Optional[str]]:
    """
    Validate phone number format.

    Args:
        phone: Phone number to validate

    Returns:
        tuple[bool, Optional[str]]: (is_valid, error_message)
    """
    # Remove spaces and dashes
    clean_phone = phone.replace(" ", "").replace("-", "")

    # Basic phone validation (10-15 digits)
    if not re.match(r"^\d{10,15}$", clean_phone):
        return False, "Phone number must be 10-15 digits"

    return True, None


def validate_family_name(name: str) -> tuple[bool, Optional[str]]:
    """
    Validate family name for genealogy.

    Args:
        name: Family name to validate

    Returns:
        tuple[bool, Optional[str]]: (is_valid, error_message)
    """
    if not name or not name.strip():
        return False, "Family name cannot be empty"

    # Length check
    MAX_FAMILY_NAME_LENGTH = 100
    if len(name) > MAX_FAMILY_NAME_LENGTH:
        return False, f"Family name too long (max {MAX_FAMILY_NAME_LENGTH} characters)"

    # Character check (allow Chinese characters and basic letters)
    if not re.match(r"^[\u4e00-\u9fa5a-zA-Z\s\-]+$", name):
        return False, "Family name contains invalid characters"

    return True, None


def validate_member_name(name: str) -> tuple[bool, Optional[str]]:
    """
    Validate member name.

    Args:
        name: Member name to validate

    Returns:
        tuple[bool, Optional[str]]: (is_valid, error_message)
    """
    if not name or not name.strip():
        return False, "Name cannot be empty"

    # Length check
    MAX_NAME_LENGTH = 100
    if len(name) > MAX_NAME_LENGTH:
        return False, f"Name too long (max {MAX_NAME_LENGTH} characters)"

    # Character check
    if not re.match(r"^[\u4e00-\u9fa5a-zA-Z\s\-\.]+$", name):
        return False, "Name contains invalid characters"

    return True, None


def sanitize_string(input_str: str, max_length: int = 255) -> str:
    """
    Sanitize and truncate a string for database storage.

    Args:
        input_str: String to sanitize
        max_length: Maximum allowed length

    Returns:
        str: Sanitized string
    """
    # Remove leading/trailing whitespace
    sanitized = input_str.strip()

    # Remove multiple consecutive spaces
    sanitized = re.sub(r"\s+", " ", sanitized)

    # Truncate if too long
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length]

    return sanitized
