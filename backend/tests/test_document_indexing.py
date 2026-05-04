import asyncio

from app.models.document import DocumentStatus
from app.services.document_ingestion import DocumentIndexingService


class FakeEmbeddingService:
    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        return [[float(index), 1.0] for index, _ in enumerate(texts)]


class FakeVectorStore:
    def __init__(self) -> None:
        self.chunks = []
        self.embeddings = []

    async def add_chunks(self, chunks, embeddings) -> None:
        self.chunks = chunks
        self.embeddings = embeddings


def test_document_indexing_generates_embeddings_and_stores_chunks() -> None:
    vector_store = FakeVectorStore()
    service = DocumentIndexingService(
        embedding_service=FakeEmbeddingService(),
        vector_store=vector_store,
    )

    response = asyncio.run(
        service.index_document(
            filename="knowledge.md",
            file_content=b"Gemini powers RAG applications. " * 80,
        )
    )

    assert response.status == DocumentStatus.INDEXED
    assert response.chunks_created == len(vector_store.chunks)
    assert len(vector_store.embeddings) == len(vector_store.chunks)
