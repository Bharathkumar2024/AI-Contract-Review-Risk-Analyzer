from __future__ import annotations

import mimetypes
import os
import re
import shutil
from pathlib import Path
from typing import Any

import fitz
from docx import Document

from src.config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE_BYTES, SUPPORTED_FILE_TYPES
from src.logger import log_error, log_info, log_warning


class DocumentParseError(ValueError):
    """Raised when a contract document cannot be parsed."""


def validate_file(file_path: str | os.PathLike[str], file_size: int | None = None) -> None:
    """Validate the uploaded document type and size."""
    path = Path(file_path)
    suffix = path.suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise DocumentParseError("Unsupported file type.")

    if file_size is None:
        file_size = path.stat().st_size
    if file_size <= 0:
        raise DocumentParseError("The uploaded file is empty.")
    if file_size > MAX_FILE_SIZE_BYTES:
        raise DocumentParseError("File is too large.")

    mime_type, _ = mimetypes.guess_type(str(path))
    if mime_type is not None:
        expected = SUPPORTED_FILE_TYPES.get(suffix)
        if expected and mime_type != expected:
            log_warning(f"MIME mismatch for {path.name}: {mime_type} expected {expected}")


def _sanitize_text(value: str) -> str:
    if not value:
        return ""
    value = value.replace("\x00", "")
    value = re.sub(r"\r\n?", "\n", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    value = re.sub(r"[ \t]+\n", "\n", value)
    return value.strip()


def _ocr_pdf_page(page: fitz.Page) -> str:
    try:
        import pytesseract
        from PIL import Image

        tesseract_candidates = [
            shutil.which("tesseract"),
            os.getenv("TESSERACT_CMD"),
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        ]
        tesseract_path = next(
            (candidate for candidate in tesseract_candidates if candidate and Path(candidate).is_file()),
            None,
        )
        if not tesseract_path:
            raise DocumentParseError(
                "Scanned PDF detected, but Tesseract OCR is not installed. Install Tesseract OCR or set TESSERACT_CMD."
            )
        pytesseract.pytesseract.tesseract_cmd = tesseract_path
        pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
        image = Image.frombytes("RGB", [pixmap.width, pixmap.height], pixmap.samples)
        return _sanitize_text(pytesseract.image_to_string(image))
    except ImportError as exc:
        raise DocumentParseError("Scanned PDF detected. Install pytesseract and Tesseract OCR to read it.") from exc
    except DocumentParseError:
        raise
    except Exception as exc:
        if "tesseract" in str(exc).lower() or exc.__class__.__name__ == "TesseractNotFoundError":
            raise DocumentParseError("Scanned PDF detected, but Tesseract OCR is not installed or not on PATH.") from exc
        raise DocumentParseError("OCR failed while reading the scanned PDF.") from exc


def parse_pdf(file_path: str | os.PathLike[str]) -> list[dict[str, Any]]:
    """Extract text and page metadata from a PDF."""
    path = Path(file_path)
    pages: list[dict[str, Any]] = []
    try:
        doc = fitz.open(str(path))
        for page_number in range(doc.page_count):
            page = doc[page_number]
            text = page.get_text("text")
            cleaned = _sanitize_text(text)
            if not cleaned and page.get_images(full=True):
                cleaned = _ocr_pdf_page(page)
            pages.append({
                "page": page_number + 1,
                "text": cleaned,
                "source": path.name,
            })
        doc.close()
        if not pages or not any(page["text"] for page in pages):
            raise DocumentParseError("Unable to extract text from the PDF.")
        log_info(f"Parsed PDF with {len(pages)} pages: {path.name}")
        return pages
    except DocumentParseError:
        raise
    except Exception as exc:  # pragma: no cover - defensive
        log_error(f"PDF parse failure for {path.name}: {exc}")
        raise DocumentParseError("Unable to extract text from the PDF.") from exc


def parse_docx(file_path: str | os.PathLike[str]) -> list[dict[str, Any]]:
    """Extract paragraphs and text from a DOCX file."""
    path = Path(file_path)
    try:
        document = Document(str(path))
        paragraphs = []
        for idx, paragraph in enumerate(document.paragraphs, start=1):
            text = _sanitize_text(paragraph.text)
            if text:
                paragraphs.append({"page": 1, "text": text, "source": path.name})

        tables = []
        for table in document.tables:
            rows = []
            for row in table.rows:
                row_values = [cell.text.strip() for cell in row.cells]
                row_text = " | ".join(filter(None, row_values))
                if row_text:
                    rows.append(row_text)
            if rows:
                tables.append({"page": 1, "text": "\n".join(rows), "source": path.name})
        combined = paragraphs + tables
        if not combined:
            raise DocumentParseError("Unable to extract text from the DOCX file.")
        log_info(f"Parsed DOCX: {path.name}")
        return combined
    except Exception as exc:  # pragma: no cover - defensive
        log_error(f"DOCX parse failure for {path.name}: {exc}")
        raise DocumentParseError("Unable to extract text from the DOCX file.") from exc


def parse_txt(file_path: str | os.PathLike[str]) -> list[dict[str, Any]]:
    """Safely read a text file using encoding fallback."""
    path = Path(file_path)
    encodings = ["utf-8", "utf-8-sig", "cp1252", "latin-1"]
    text = ""
    for encoding in encodings:
        try:
            text = path.read_text(encoding=encoding)
            break
        except UnicodeDecodeError:
            continue
        except OSError as exc:
            raise DocumentParseError("Unable to extract text from the TXT file.") from exc

    if not text.strip():
        raise DocumentParseError("The uploaded file is empty.")

    cleaned = _sanitize_text(text)
    pages = [{"page": 1, "text": cleaned, "source": path.name}]
    log_info(f"Parsed TXT: {path.name}")
    return pages


def parse_document(file_path: str | os.PathLike[str]) -> list[dict[str, Any]]:
    """Parse a supported file into page-based text blocks."""
    path = Path(file_path)
    try:
        file_size = path.stat().st_size
    except OSError as exc:
        raise DocumentParseError("The uploaded file could not be found or read.") from exc
    validate_file(path, file_size)
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        return parse_pdf(path)
    if suffix == ".docx":
        return parse_docx(path)
    if suffix == ".txt":
        return parse_txt(path)
    raise DocumentParseError("Unsupported file type.")
