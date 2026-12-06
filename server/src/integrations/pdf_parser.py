import io
import re
from pathlib import Path

from pypdf import PdfReader

from src.core.exceptions import DocumentParseError
from src.core.logging import get_logger

logger = get_logger(__name__)


def _clean_extracted_text(raw_text: str) -> str:
    """Normalize excessive whitespace while preserving line breaks between sections."""
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in raw_text.splitlines()]
    cleaned = "\n".join(line for line in lines if line)
    return cleaned.strip()


def extract_text_from_pdf_bytes(data: bytes, filename: str = "resume.pdf") -> str:
    """Extract and clean text from all pages of an in-memory PDF file."""
    if not data:
        raise DocumentParseError(f"Uploaded file '{filename}' is empty.")

    try:
        reader = PdfReader(io.BytesIO(data))
        pages_text = [page.extract_text() or "" for page in reader.pages]
    except Exception as exc:
        logger.exception("Failed to parse PDF '%s'", filename)
        raise DocumentParseError(f"Could not read PDF '{filename}'.", detail=str(exc)) from exc

    full_text = _clean_extracted_text("\n".join(pages_text))
    if not full_text:
        raise DocumentParseError(
            f"No selectable text found in '{filename}'. If this is a scanned image PDF, OCR is required."
        )

    logger.info("Extracted %d characters across %d page(s) from '%s'", len(full_text), len(reader.pages), filename)
    return full_text


def extract_text_from_pdf(file_path: Path) -> str:
    """Extract and clean text from all pages of a PDF file on disk."""
    if   not file_path.exists() or not file_path.is_file():
        raise DocumentParseError(f"PDF file not found: {file_path}")

    return extract_text_from_pdf_bytes(file_path.read_bytes(), filename=file_path.name)
