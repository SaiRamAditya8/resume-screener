"""
Resume file parser.

Responsible for ingesting raw resume files (PDF, DOCX, or images) and
converting them to a normalised plain-text representation. Acts as the first
stage in the screening pipeline before PII stripping and structured extraction.

Supported formats: .pdf, .docx, .png, .jpg, .jpeg, .tiff

OCR fallback: PDFs with fewer than 100 characters of extractable text are
treated as scanned documents and re-processed via pytesseract.
"""

from __future__ import annotations

import logging
import re
import sys
import unicodedata
from pathlib import Path

import pdfplumber
import pytesseract
from docx import Document
from pdf2image import convert_from_path
from PIL import Image

logger = logging.getLogger(__name__)

# Minimum number of characters that counts as "real" extracted text.
# PDFs below this threshold are assumed to be scanned images.
_OCR_FALLBACK_THRESHOLD = 100

# File extensions routed to the image OCR path.
_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tiff"}


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _clean(text: str) -> str:
    """
    Remove null bytes, normalise unicode to NFC, collapse runs of whitespace,
    and strip leading/trailing blank lines from extracted text.

    Args:
        text: Raw text string from any parser.

    Returns:
        Cleaned, normalised text.
    """
    # Remove null bytes that some PDF extractors leave behind.
    text = text.replace("\x00", "")

    # Normalise unicode (e.g. ligatures, fancy quotes) to NFC composed form.
    text = unicodedata.normalize("NFC", text)

    # Replace Windows-style CRLF and bare CR with a single newline.
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Collapse runs of horizontal whitespace (spaces/tabs) to a single space,
    # but preserve intentional line breaks.
    text = re.sub(r"[^\S\n]+", " ", text)

    # Collapse more than two consecutive blank lines down to two.
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Strip leading/trailing whitespace from the whole document.
    return text.strip()


def _ocr_pdf(file_path: str) -> str:
    """
    Render every page of a PDF to an image and run pytesseract OCR on each.

    Used as a fallback when pdfplumber yields little or no selectable text,
    which happens with scanned / image-based PDFs.

    Args:
        file_path: Absolute or relative path to the PDF file on disk.

    Returns:
        Concatenated OCR text from all pages, separated by newlines.
    """
    logger.info("Running OCR fallback on PDF: %s", file_path)

    # Render each PDF page to a PIL Image at 300 DPI for good OCR accuracy.
    pages = convert_from_path(file_path, dpi=300)
    logger.debug("PDF rendered to %d page image(s) for OCR", len(pages))

    page_texts: list[str] = []
    for i, page_image in enumerate(pages, start=1):
        # Run tesseract on the rendered page image.
        page_text = pytesseract.image_to_string(page_image)
        logger.debug("OCR page %d: %d chars extracted", i, len(page_text))
        page_texts.append(page_text)

    # Join all pages with a newline separator.
    return "\n".join(page_texts)


# ---------------------------------------------------------------------------
# Format-specific parsers
# ---------------------------------------------------------------------------


def _parse_pdf(file_path: str) -> str:
    """
    Extract text from a PDF file, with OCR fallback for scanned documents.

    Strategy:
        1. Use pdfplumber to extract selectable text from every page.
        2. If the total extracted text is under _OCR_FALLBACK_THRESHOLD chars,
           assume the PDF is scanned and re-run via pytesseract OCR.

    Args:
        file_path: Path to the .pdf file.

    Returns:
        Extracted text as a single string.

    Raises:
        ValueError: If pdfplumber cannot open the file.
    """
    logger.info("Parsing PDF: %s", file_path)

    try:
        with pdfplumber.open(file_path) as pdf:
            page_texts: list[str] = []
            for i, page in enumerate(pdf.pages, start=1):
                # extract_text() returns None for blank/image-only pages.
                page_text = page.extract_text() or ""
                logger.debug("pdfplumber page %d: %d chars", i, len(page_text))
                page_texts.append(page_text)

        text = "\n".join(page_texts)

    except Exception as exc:
        raise ValueError(f"Failed to open PDF '{file_path}': {exc}") from exc

    # Check if the extracted text is substantial enough to be usable.
    if len(text.strip()) < _OCR_FALLBACK_THRESHOLD:
        logger.warning(
            "PDF '%s' yielded only %d chars via pdfplumber — falling back to OCR",
            file_path,
            len(text.strip()),
        )
        text = _ocr_pdf(file_path)

    return text


def _parse_docx(file_path: str) -> str:
    """
    Extract text from a .docx file, including table cell content.

    python-docx iterates the document body in reading order. Tables are
    visited separately because their cells sit outside the normal paragraph
    flow and would otherwise be silently skipped.

    Args:
        file_path: Path to the .docx file.

    Returns:
        Extracted text with paragraphs and table cells joined by newlines.

    Raises:
        ValueError: If python-docx cannot open the file.
    """
    logger.info("Parsing DOCX: %s", file_path)

    try:
        doc = Document(file_path)
    except Exception as exc:
        raise ValueError(f"Failed to open DOCX '{file_path}': {exc}") from exc

    lines: list[str] = []

    # Extract paragraph text in document order.
    for para in doc.paragraphs:
        if para.text.strip():
            lines.append(para.text)
            logger.debug("DOCX paragraph: %d chars", len(para.text))

    # Extract text from every cell in every table.
    # Table cells often hold skills matrices, contact grids, and date columns.
    for table_idx, table in enumerate(doc.tables):
        for row in table.rows:
            row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_cells:
                # Join cells in a row with a tab so column alignment is preserved.
                lines.append("\t".join(row_cells))
        logger.debug("DOCX table %d: %d rows processed", table_idx, len(table.rows))

    return "\n".join(lines)


def _parse_image(file_path: str) -> str:
    """
    Run pytesseract OCR directly on an image file.

    Args:
        file_path: Path to a .png, .jpg, .jpeg, or .tiff file.

    Returns:
        OCR-extracted text string.

    Raises:
        ValueError: If the image cannot be opened by PIL.
    """
    logger.info("Parsing image via OCR: %s", file_path)

    try:
        image = Image.open(file_path)
    except Exception as exc:
        raise ValueError(f"Failed to open image '{file_path}': {exc}") from exc

    text = pytesseract.image_to_string(image)
    logger.debug("Image OCR: %d chars extracted from '%s'", len(text), file_path)
    return text


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def parse_resume(file_path: str) -> str:
    """
    Parse a resume file and return its content as clean, normalised plain text.

    Detects the file format from the extension, dispatches to the appropriate
    parser, applies OCR fallback for scanned PDFs, and returns a cleaned string
    ready for PII stripping and LLM extraction.

    Supported extensions: .pdf, .docx, .png, .jpg, .jpeg, .tiff

    Args:
        file_path: Absolute or relative path to the resume file on disk.

    Returns:
        Normalised plain-text content of the resume. Never empty for a
        successfully parsed file; may be short for blank documents.

    Raises:
        ValueError: If the file extension is not supported, or if the
                    underlying parser fails to open/read the file.
    """
    path = Path(file_path)
    ext = path.suffix.lower()

    logger.info("parse_resume called | file='%s' | extension='%s'", path.name, ext)

    # Dispatch to the format-specific parser based on file extension.
    if ext == ".pdf":
        raw_text = _parse_pdf(str(path))

    elif ext == ".docx":
        raw_text = _parse_docx(str(path))

    elif ext in _IMAGE_EXTENSIONS:
        raw_text = _parse_image(str(path))

    else:
        raise ValueError(
            f"Unsupported file format '{ext}'. "
            f"Accepted formats: .pdf, .docx, .png, .jpg, .jpeg, .tiff"
        )

    # Apply cleaning regardless of which parser ran.
    cleaned = _clean(raw_text)

    logger.info(
        "parse_resume complete | file='%s' | raw=%d chars | cleaned=%d chars",
        path.name,
        len(raw_text),
        len(cleaned),
    )

    return cleaned


# ---------------------------------------------------------------------------
# CLI entry point for isolated testing
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python -m app.parser <path/to/resume>", file=sys.stderr)
        sys.exit(1)

    # Set up basic logging so pipeline steps are visible in the terminal.
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(levelname)s %(name)s: %(message)s",
    )

    extracted = parse_resume(sys.argv[1])
    print(extracted)
