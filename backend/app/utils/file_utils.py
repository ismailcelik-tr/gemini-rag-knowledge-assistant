from __future__ import annotations

from pathlib import Path
from typing import Optional

ALLOWED_DOCUMENT_EXTENSIONS = {".pdf", ".txt", ".md", ".markdown"}


def sanitize_filename(filename: Optional[str]) -> str:
    if not filename:
        return "uploaded_document"

    return Path(filename).name.strip() or "uploaded_document"


def get_file_extension(filename: str) -> str:
    return Path(filename).suffix.lower()


def is_supported_document(filename: str) -> bool:
    return get_file_extension(filename) in ALLOWED_DOCUMENT_EXTENSIONS


def allowed_document_types() -> list[str]:
    return sorted(ALLOWED_DOCUMENT_EXTENSIONS)
