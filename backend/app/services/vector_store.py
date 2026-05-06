from __future__ import annotations

import asyncio
from typing import Any, Optional

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.core.config import get_settings
from app.models.chat import SourceReference
from app.services.chunker import TextChunk


class VectorStoreError(RuntimeError):
    pass


class VectorStore:
    def __init__(
        self,
        persist_path: Optional[str] = None,
        collection_name: Optional[str] = None,
        client: Optional[Any] = None,
    ) -> None:
        settings = get_settings()
        self.persist_path = persist_path or settings.vector_db_path
        self.collection_name = collection_name or settings.vector_collection_name
        self.client = client or chromadb.PersistentClient(
            path=self.persist_path,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self.collection = self.client.get_or_create_collection(name=self.collection_name)

    async def add_chunks(self, chunks: list[TextChunk], embeddings: list[list[float]]) -> None:
        await asyncio.to_thread(self._add_chunks_sync, chunks, embeddings)

    async def similarity_search(self, query_embedding: list[float], top_k: int = 5) -> list[SourceReference]:
        return await asyncio.to_thread(self._similarity_search_sync, query_embedding, top_k)

    def _add_chunks_sync(self, chunks: list[TextChunk], embeddings: list[list[float]]) -> None:
        if not chunks:
            return
        if len(chunks) != len(embeddings):
            raise VectorStoreError("Chunk count and embedding count must match.")

        self.collection.upsert(
            ids=[chunk.chunk_id for chunk in chunks],
            embeddings=embeddings,
            documents=[chunk.content for chunk in chunks],
            metadatas=[
                {
                    "document_id": chunk.document_id,
                    "chunk_id": chunk.chunk_id,
                    "chunk_index": chunk.index,
                    "filename": chunk.filename or "",
                    "page_number": chunk.page_number if chunk.page_number is not None else -1,
                }
                for chunk in chunks
            ],
        )

    def _similarity_search_sync(self, query_embedding: list[float], top_k: int = 5) -> list[SourceReference]:
        if not query_embedding:
            raise VectorStoreError("Query embedding cannot be empty.")
        if top_k <= 0:
            raise VectorStoreError("top_k must be greater than zero.")

        result = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas"],
        )

        ids = result.get("ids", [[]])[0]
        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]

        sources: list[SourceReference] = []
        for index, chunk_id in enumerate(ids):
            metadata = metadatas[index] or {}
            content = documents[index] or ""
            sources.append(
                SourceReference(
                    document_id=str(metadata.get("document_id", "")),
                    chunk_id=str(metadata.get("chunk_id", chunk_id)),
                    content_preview=self._preview(content),
                    filename=metadata.get("filename"),
                    page_number=metadata.get("page_number") if metadata.get("page_number") != -1 else None,
                )
            )

        return sources

    def _preview(self, content: str, max_length: int = 300) -> str:
        normalized = " ".join(content.split())
        if len(normalized) <= max_length:
            return normalized

        return f"{normalized[: max_length - 3]}..."
