import asyncio

from app.models.chat import SourceReference
from app.services.rag_service import GeminiAnswerGenerator, RAGService


class FakeEmbeddingService:
    async def embed_query(self, query: str) -> list[float]:
        return [1.0, 0.0]


class FakeVectorStore:
    async def similarity_search(self, query_embedding: list[float], top_k: int = 5) -> list[SourceReference]:
        return [
            SourceReference(
                document_id="doc_1",
                chunk_id="chunk_1",
                content_preview="Gemini is used to generate grounded answers.",
                filename="manual.pdf",
                page_number=5,
            )
        ]


class FakeAnswerGenerator:
    async def generate_answer(self, question: str, sources: list[SourceReference]) -> str:
        return f"Grounded answer using {sources[0].chunk_id}"


def test_rag_service_retrieves_sources_and_generates_answer() -> None:
    service = RAGService(
        embedding_service=FakeEmbeddingService(),
        vector_store=FakeVectorStore(),
        answer_generator=FakeAnswerGenerator(),
    )

    response = asyncio.run(service.ask(question="How does it answer?", top_k=3))

    assert response.answer == "Grounded answer using chunk_1"
    assert response.sources[0].document_id == "doc_1"


def test_answer_generator_returns_no_context_message_without_sources() -> None:
    generator = GeminiAnswerGenerator(api_key="test-key", client=object())

    answer = asyncio.run(generator.generate_answer(question="Anything?", sources=[]))

    assert answer == "I could not find relevant context in the indexed documents."
