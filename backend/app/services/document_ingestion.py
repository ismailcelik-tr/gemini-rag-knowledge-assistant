from __future__ import annotations

from uuid import uuid4

from app.models.document import DocumentStatus, DocumentUploadResponse
from app.services.chunker import TextChunker
from app.services.document_loader import DocumentLoader, DocumentLoaderError


class DocumentIngestionError(ValueError):
    pass


class DocumentIngestionService:
    def __init__(
        self,
        document_loader: DocumentLoader | None = None,
        chunker: TextChunker | None = None,
    ) -> None:
        self.document_loader = document_loader or DocumentLoader()
        self.chunker = chunker or TextChunker()

    def ingest(self, filename: str, file_content: bytes) -> DocumentUploadResponse:
        document_id = f"doc_{uuid4().hex[:12]}"

        try:
            extracted_text = self.document_loader.extract_text_from_bytes(
                filename=filename,
                file_content=file_content,
            )
        except DocumentLoaderError as exc:
            raise DocumentIngestionError(str(exc)) from exc

        if not extracted_text:
            raise DocumentIngestionError("No readable text could be extracted from the document.")

        chunks = self.chunker.split(document_id=document_id, text=extracted_text)
        if not chunks:
            raise DocumentIngestionError("Document text could not be split into chunks.")

        return DocumentUploadResponse(
            document_id=document_id,
            filename=filename,
            chunks_created=len(chunks),
            status=DocumentStatus.EXTRACTED,
            message="Document text extracted and chunked. Vector indexing will be connected next.",
        )
