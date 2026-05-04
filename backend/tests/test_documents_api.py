from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_upload_document_extracts_text_and_chunks() -> None:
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

    assert response.status_code == 202
    body = response.json()
    assert body["document_id"].startswith("doc_")
    assert body["filename"] == "example.md"
    assert body["chunks_created"] == 1
    assert body["status"] == "extracted"


def test_upload_document_rejects_unsupported_file_type() -> None:
    response = client.post(
        "/documents/upload",
        files={"file": ("image.png", b"not supported", "image/png")},
    )

    assert response.status_code == 400
    assert "Unsupported file type" in response.json()["detail"]
