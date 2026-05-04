from __future__ import annotations

from app.models.chat import SourceReference
from app.services.chunker import TextChunk


class VectorStore:
    async def add_chunks(self, chunks: list[TextChunk], embeddings: list[list[float]]) -> None:
        raise NotImplementedError("ChromaDB persistence will be implemented next.")

    async def similarity_search(self, query_embedding: list[float], top_k: int = 5) -> list[SourceReference]:
        raise NotImplementedError("Vector similarity search will be implemented next.")
