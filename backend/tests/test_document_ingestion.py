import pytest

from app.models.document import DocumentStatus
from app.services.document_ingestion import DocumentIngestionError, DocumentIngestionService
from app.services.document_loader import DocumentLoader, DocumentLoaderError
from app.utils.file_utils import sanitize_filename


def test_document_loader_extracts_markdown_text() -> None:
    loader = DocumentLoader()

    extracted_doc = loader.extract_text_from_bytes(
        filename="notes.md",
        file_content=b"# Gemini RAG\n\nThis document explains retrieval.",
    )

    assert "Gemini RAG" in extracted_doc.full_text
    assert "retrieval" in extracted_doc.full_text


def test_document_loader_rejects_empty_file() -> None:
    loader = DocumentLoader()

    with pytest.raises(DocumentLoaderError, match="empty"):
        loader.extract_text_from_bytes(filename="empty.txt", file_content=b"")


def test_document_ingestion_returns_chunk_count() -> None:
    service = DocumentIngestionService()

    response = service.ingest(
        filename="knowledge.md",
        file_content=b"Gemini API enables AI application development. " * 80,
    )

    assert response.document_id.startswith("doc_")
    assert response.filename == "knowledge.md"
    assert response.chunks_created >= 1
    assert response.status == DocumentStatus.EXTRACTED


def test_document_ingestion_rejects_whitespace_only_text() -> None:
    service = DocumentIngestionService()

    with pytest.raises(DocumentIngestionError, match="No readable text"):
        service.ingest(filename="blank.txt", file_content=b"   \n\n\t")


def test_sanitize_filename_strips_paths() -> None:
    assert sanitize_filename("../../secret.md") == "secret.md"
