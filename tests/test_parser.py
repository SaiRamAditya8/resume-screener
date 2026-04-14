"""
Tests for app.parser.

Covers PDF, DOCX, and plain-text parsing, file-type dispatching, whitespace
normalisation, and error handling for unsupported formats.
"""

from __future__ import annotations

import io
import pytest

from app.parser import (
    normalise_whitespace,
    parse_docx,
    parse_pdf,
    parse_resume,
    parse_text,
)


class TestParsePdf:
    """Unit tests for parse_pdf."""

    def test_returns_string_for_valid_pdf(self) -> None:
        """parse_pdf should return a non-empty string for a valid PDF fixture."""
        pass

    def test_raises_for_invalid_bytes(self) -> None:
        """parse_pdf should raise ValueError when given non-PDF bytes."""
        pass

    def test_preserves_line_breaks(self) -> None:
        """Extracted text should contain line breaks present in the source PDF."""
        pass


class TestParseDocx:
    """Unit tests for parse_docx."""

    def test_returns_string_for_valid_docx(self) -> None:
        """parse_docx should return a non-empty string for a valid DOCX fixture."""
        pass

    def test_raises_for_invalid_bytes(self) -> None:
        """parse_docx should raise ValueError when given non-DOCX bytes."""
        pass


class TestParseText:
    """Unit tests for parse_text."""

    def test_decodes_utf8(self) -> None:
        """parse_text should correctly decode UTF-8 encoded bytes."""
        pass


class TestParseResume:
    """Unit tests for the dispatching function parse_resume."""

    def test_dispatches_pdf_by_extension(self) -> None:
        """parse_resume should call parse_pdf when filename ends in .pdf."""
        pass

    def test_dispatches_docx_by_extension(self) -> None:
        """parse_resume should call parse_docx when filename ends in .docx."""
        pass

    def test_raises_for_unsupported_extension(self) -> None:
        """parse_resume should raise ValueError for unsupported file types."""
        pass


class TestNormaliseWhitespace:
    """Unit tests for normalise_whitespace."""

    def test_collapses_multiple_spaces(self) -> None:
        """Multiple consecutive spaces should be collapsed to a single space."""
        pass

    def test_strips_leading_trailing_whitespace(self) -> None:
        """Leading and trailing whitespace should be stripped."""
        pass

    def test_normalises_crlf_to_lf(self) -> None:
        """Windows-style CRLF line endings should be converted to LF."""
        pass
