from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import Optional

from pypdf import PdfReader

from app.utils.file_utils import get_file_extension


@dataclass(frozen=True)
class ExtractedPage:
    content: str
    page_number: Optional[int] = None


@dataclass(frozen=True)
class ExtractedDocument:
    filename: str
    pages: list[ExtractedPage]

    @property
    def full_text(self) -> str:
        return "\n".join(p.content for p in self.pages)


class DocumentLoaderError(ValueError):
    pass


class DocumentLoader:
    def extract_text(self, file_path: Path) -> ExtractedDocument:
        return self.extract_text_from_bytes(
            filename=file_path.name,
            file_content=file_path.read_bytes(),
        )

    def extract_text_from_bytes(self, filename: str, file_content: bytes) -> ExtractedDocument:
        if not file_content:
            raise DocumentLoaderError("Uploaded file is empty.")

        extension = get_file_extension(filename)

        if extension == ".pdf":
            pages = self._extract_pdf_pages(file_content)
        elif extension in {".txt", ".md", ".markdown"}:
            pages = [self._extract_plain_text_page(file_content)]
        else:
            raise DocumentLoaderError(f"Unsupported file extension: {extension}")

        return ExtractedDocument(filename=filename, pages=pages)

    def _extract_plain_text_page(self, file_content: bytes) -> ExtractedPage:
        try:
            content = file_content.decode("utf-8").strip()
            return ExtractedPage(content=content, page_number=1)
        except UnicodeDecodeError as exc:
            raise DocumentLoaderError("Plain text documents must be UTF-8 encoded.") from exc

    def _extract_pdf_pages(self, file_content: bytes) -> list[ExtractedPage]:
        try:
            reader = PdfReader(BytesIO(file_content))
            return [
                ExtractedPage(content=page.extract_text() or "", page_number=i + 1)
                for i, page in enumerate(reader.pages)
            ]
        except Exception as exc:
            raise DocumentLoaderError("Could not extract text from PDF document.") from exc
