"""Safe PDF file validation."""

import mimetypes
from pathlib import Path
import re


PDF_MIME_TYPES = {"application/pdf"}


def safe_filename(filename: str) -> str:
    filename = Path(filename).name
    filename = re.sub(r"[^A-Za-z0-9._ -]", "_", filename).strip(" .")
    return filename or "document.pdf"


def validate_pdf_filename(filename: str) -> bool:
    return Path(safe_filename(filename)).suffix.lower() == ".pdf"


def validate_pdf_mime(filename: str, content_type: str | None) -> bool:
    guessed = mimetypes.guess_type(filename)[0]
    return (
        (content_type or "").lower() in PDF_MIME_TYPES
        or guessed == "application/pdf"
    )
