from __future__ import annotations

from io import BytesIO
from pathlib import Path

from pypdf import PdfReader

from app.utils.file_utils import get_file_extension


class DocumentLoaderError(ValueError):
    pass


class DocumentLoader:
    def extract_text(self, file_path: Path) -> str:
        return self.extract_text_from_bytes(
            filename=file_path.name,
            file_content=file_path.read_bytes(),
        )

    def extract_text_from_bytes(self, filename: str, file_content: bytes) -> str:
        if not file_content:
            raise DocumentLoaderError("Uploaded file is empty.")

        extension = get_file_extension(filename)

        if extension == ".pdf":
            return self._extract_pdf_text(file_content)
        if extension in {".txt", ".md", ".markdown"}:
            return self._extract_plain_text(file_content)

        raise DocumentLoaderError(f"Unsupported file extension: {extension}")

    def _extract_plain_text(self, file_content: bytes) -> str:
        try:
            return file_content.decode("utf-8").strip()
        except UnicodeDecodeError as exc:
            raise DocumentLoaderError("Plain text documents must be UTF-8 encoded.") from exc

    def _extract_pdf_text(self, file_content: bytes) -> str:
        try:
            reader = PdfReader(BytesIO(file_content))
            page_text = [page.extract_text() or "" for page in reader.pages]
        except Exception as exc:
            raise DocumentLoaderError("Could not extract text from PDF document.") from exc

        return "\n".join(page_text).strip()
