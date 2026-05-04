from __future__ import annotations

from pathlib import Path


class DocumentLoader:
    def extract_text(self, file_path: Path) -> str:
        raise NotImplementedError("Text extraction for PDF, TXT, and Markdown will be implemented next.")
