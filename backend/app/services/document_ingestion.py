from __future__ import annotations

from dataclasses import dataclass
from uuid import uuid4

from app.core.config import get_settings
from app.models.document import DocumentStatus, DocumentUploadResponse
from app.services.chunker import TextChunk, TextChunker
from app.services.document_loader import DocumentLoader, DocumentLoaderError
from app.services.embeddings import EmbeddingService, EmbeddingServiceError
from app.services.vector_store import VectorStore, VectorStoreError


class DocumentIngestionError(ValueError):
    pass


class DocumentIndexingError(RuntimeError):
    pass


@dataclass(frozen=True)
class IngestedDocument:
    document_id: str
    filename: str
    text: str
    chunks: list[TextChunk]


class DocumentIngestionService:
    def __init__(
        self,
        document_loader: DocumentLoader | None = None,
        chunker: TextChunker | None = None,
    ) -> None:
        settings = get_settings()
        self.document_loader = document_loader or DocumentLoader()
        self.chunker = chunker or TextChunker(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
        )

    def ingest(self, filename: str, file_content: bytes) -> DocumentUploadResponse:
        document = self.prepare_document(filename=filename, file_content=file_content)
        return DocumentUploadResponse(
            document_id=document.document_id,
            filename=document.filename,
            chunks_created=len(document.chunks),
            status=DocumentStatus.EXTRACTED,
            message="Document text extracted and chunked. Vector indexing will be connected next.",
        )

    def prepare_document(self, filename: str, file_content: bytes) -> IngestedDocument:
        document_id = f"doc_{uuid4().hex[:12]}"

        try:
            extracted_doc = self.document_loader.extract_text_from_bytes(
                filename=filename,
                file_content=file_content,
            )
        except DocumentLoaderError as exc:
            raise DocumentIngestionError(str(exc)) from exc

        all_chunks: list[TextChunk] = []
        for page in extracted_doc.pages:
            if not page.content.strip():
                continue

            chunks = self.chunker.split(
                document_id=document_id,
                text=page.content,
                filename=filename,
                page_number=page.page_number,
            )
            all_chunks.extend(chunks)

        if not all_chunks:
            raise DocumentIngestionError("No readable text could be extracted from the document.")

        return IngestedDocument(
            document_id=document_id,
            filename=filename,
            text=extracted_doc.full_text,
            chunks=all_chunks,
        )


class DocumentIndexingService:
    def __init__(
        self,
        ingestion_service: DocumentIngestionService | None = None,
        embedding_service: EmbeddingService | None = None,
        vector_store: VectorStore | None = None,
    ) -> None:
        self.ingestion_service = ingestion_service or DocumentIngestionService()
        self.embedding_service = embedding_service or EmbeddingService()
        self.vector_store = vector_store or VectorStore()

    async def index_document(self, filename: str, file_content: bytes) -> DocumentUploadResponse:
        document = self.ingestion_service.prepare_document(
            filename=filename,
            file_content=file_content,
        )

        try:
            embeddings = await self.embedding_service.embed_texts(
                [chunk.content for chunk in document.chunks]
            )
            await self.vector_store.add_chunks(chunks=document.chunks, embeddings=embeddings)
        except (EmbeddingServiceError, VectorStoreError) as exc:
            raise DocumentIndexingError(str(exc)) from exc

        return DocumentUploadResponse(
            document_id=document.document_id,
            filename=document.filename,
            chunks_created=len(document.chunks),
            status=DocumentStatus.INDEXED,
            message="Document indexed successfully.",
        )
