from pathlib import Path
from typing import Union

from fastapi import UploadFile


def _normalize_text(text: str) -> str:
    """Basic normalization of extracted text."""
    # Collapse multiple whitespace characters, normalize newlines.
    return " ".join(text.split())


async def extract_text_from_upload(file: UploadFile) -> str:
    """
    Extract text from an uploaded file (PDF, DOCX, or plain text).

    For simplicity and portability, this implementation:
    - Treats `.txt` as UTF-8 text
    - Uses a very lightweight approach for unsupported binary formats
      (you can plug in pdfminer / python-docx as needed)
    """
    suffix = Path(file.filename or "").suffix.lower()
    content = await file.read()

    if suffix in {".txt", ""}:
        text = content.decode("utf-8", errors="ignore")
        return _normalize_text(text)

    # For PDFs/DOCX, fallback to naive text extraction to avoid heavy dependencies.
    # In a real system you would integrate `pdfminer.six` / `python-docx`.
    try:
        text = content.decode("utf-8", errors="ignore")
    except Exception:
        text = ""
    return _normalize_text(text)


