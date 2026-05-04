from fastapi.testclient import TestClient

from app.api.routes_documents import get_document_indexing_service
from app.main import app
from app.models.document import DocumentStatus, DocumentUploadResponse


client = TestClient(app)


class FakeDocumentIndexingService:
    async def index_document(self, filename: str, file_content: bytes) -> DocumentUploadResponse:
        return DocumentUploadResponse(
            document_id="doc_test",
            filename=filename,
            chunks_created=1,
            status=DocumentStatus.INDEXED,
            message="Document indexed successfully.",
        )


def test_upload_document_extracts_text_and_chunks() -> None:
    app.dependency_overrides[get_document_indexing_service] = lambda: FakeDocumentIndexingService()

    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "example.md",
                b"# Example\n\nThis is a sample document for RAG testing.",
                "text/markdown",
            )
        },
    )

    app.dependency_overrides.clear()

    assert response.status_code == 202
    body = response.json()
    assert body["document_id"] == "doc_test"
    assert body["filename"] == "example.md"
    assert body["chunks_created"] == 1
    assert body["status"] == "indexed"


def test_upload_document_rejects_unsupported_file_type() -> None:
    response = client.post(
        "/documents/upload",
        files={"file": ("image.png", b"not supported", "image/png")},
    )

    assert response.status_code == 400
    assert "Unsupported file type" in response.json()["detail"]
