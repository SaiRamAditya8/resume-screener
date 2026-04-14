"""
PII (Personally Identifiable Information) stripper.

Removes or redacts personal identifiers from resume text and structured
candidate profiles before they are persisted or scored. This includes names,
email addresses, phone numbers, physical addresses, URLs, and social handles.
Helps reduce unconscious bias in downstream scoring.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class PIIReport:
    """Summary of PII fields detected and redacted from a single document."""

    had_name: bool
    had_email: bool
    had_phone: bool
    had_address: bool
    had_linkedin: bool
    had_github: bool
    redaction_count: int


def strip_name(text: str) -> str:
    """
    Detect and redact candidate name(s) from resume text using NER.

    Args:
        text: Raw or partially cleaned resume text.

    Returns:
        Text with detected names replaced by the placeholder '[NAME]'.
    """
    pass


def strip_email(text: str) -> str:
    """
    Remove email addresses from resume text via regex.

    Args:
        text: Resume text that may contain email addresses.

    Returns:
        Text with email addresses replaced by '[EMAIL]'.
    """
    pass


def strip_phone(text: str) -> str:
    """
    Remove phone numbers (various international formats) from resume text.

    Args:
        text: Resume text that may contain phone numbers.

    Returns:
        Text with phone numbers replaced by '[PHONE]'.
    """
    pass


def strip_address(text: str) -> str:
    """
    Remove physical addresses and location details from resume text.

    Args:
        text: Resume text that may contain addresses.

    Returns:
        Text with detected addresses replaced by '[ADDRESS]'.
    """
    pass


def strip_social_handles(text: str) -> str:
    """
    Remove LinkedIn URLs, GitHub handles, and other social profile links.

    Args:
        text: Resume text that may contain social profile references.

    Returns:
        Text with social handles and URLs replaced by '[PROFILE_URL]'.
    """
    pass


def strip_all_pii(text: str) -> tuple[str, PIIReport]:
    """
    Apply all PII strippers sequentially and return the cleaned text and a
    report of what was found and redacted.

    Args:
        text: Raw resume text.

    Returns:
        A tuple of (cleaned_text, PIIReport).
    """
    pass
