from fastapi.testclient import TestClient

from app.api.routes_chat import get_rag_service
from app.main import app
from app.models.chat import AskResponse, SourceReference


class FakeRAGService:
    async def ask(self, question: str, top_k: int = 5) -> AskResponse:
        return AskResponse(
            answer=f"Answer for: {question}",
            sources=[
                SourceReference(
                    document_id="doc_1",
                    chunk_id="chunk_1",
                    content_preview="Relevant source text.",
                    filename="test.pdf",
                    page_number=1,
                )
            ],
        )


def test_chat_ask_uses_rag_service() -> None:
    app.dependency_overrides[get_rag_service] = lambda: FakeRAGService()
    client = TestClient(app)

    response = client.post(
        "/chat/ask",
        json={"question": "What is this about?", "top_k": 3},
    )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()
    assert body["answer"] == "Answer for: What is this about?"
    assert body["sources"][0]["chunk_id"] == "chunk_1"
