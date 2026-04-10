"""
Date validation and formatting utilities
"""

import structlog
from datetime import datetime, date
from typing import Optional

logger = structlog.get_logger(__name__)


def validate_birth_death_dates(
    birth_date: Optional[date],
    death_date: Optional[date],
) -> tuple[bool, Optional[str]]:
    """
    Validate birth and death dates for logical consistency.

    Args:
        birth_date: Birth date
        death_date: Death date

    Returns:
        tuple[bool, Optional[str]]: (is_valid, error_message)
    """
    if birth_date is None:
        return True, None

    # Validate birth date is not in future
    if birth_date > date.today():
        return False, "Birth date cannot be in the future"

    # Validate death date if provided
    if death_date is not None:
        # Death cannot be before birth
        if death_date < birth_date:
            return False, "Death date cannot be before birth date"

        # Death date cannot be in future
        if death_date > date.today():
            return False, "Death date cannot be in the future"

        # Validate reasonable lifespan
        age = (death_date - birth_date).days / 365.25
        if age > 150:  # Maximum reasonable age
            return False, "Invalid lifespan (over 150 years)"

    return True, None


def format_date_chinese(date_obj: date) -> str:
    """
    Format date in Chinese format.

    Args:
        date_obj: Date to format

    Returns:
        str: Formatted date string
    """
    return date_obj.strftime("%Y年%m月%d日")


def calculate_age(birth_date: date, reference_date: Optional[date] = None) -> int:
    """
    Calculate age from birth date.

    Args:
        birth_date: Birth date
        reference_date: Reference date (defaults to today)

    Returns:
        int: Age in years
    """
    if reference_date is None:
        reference_date = date.today()

    years = reference_date.year - birth_date.year

    # Adjust if birthday hasn't occurred yet this year
    if (reference_date.month, reference_date.day) < (birth_date.month, birth_date.day):
        years -= 1

    return years


def validate_year(year: int) -> tuple[bool, Optional[str]]:
    """
    Validate a year is within reasonable range.

    Args:
        year: Year to validate

    Returns:
        tuple[bool, Optional[str]]: (is_valid, error_message)
    """
    current_year = datetime.now().year

    # Year cannot be in future
    if year > current_year:
        return False, f"Year {year} cannot be in the future"

    # Reasonable minimum year (e.g., 1800 for genealogy)
    MIN_REASONABLE_YEAR = 1800
    if year < MIN_REASONABLE_YEAR:
        return False, f"Year {year} is too far in the past"

    return True, None
