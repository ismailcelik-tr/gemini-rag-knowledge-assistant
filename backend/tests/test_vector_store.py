import asyncio

import pytest

from app.models.chat import SourceReference
from app.services.chunker import TextChunk
from app.services.vector_store import VectorStore, VectorStoreError


def test_vector_store_adds_and_retrieves_chunks(tmp_path) -> None:
    store = VectorStore(
        persist_path=str(tmp_path / "chroma"),
        collection_name="test_chunks",
    )
    chunks = [
        TextChunk(
            chunk_id="chunk_ai",
            document_id="doc_1",
            content="Gemini helps developers build AI applications.",
            index=0,
        ),
        TextChunk(
            chunk_id="chunk_cloud",
            document_id="doc_1",
            content="Cloud Run runs containerized backend services.",
            index=1,
        ),
    ]

    asyncio.run(store.add_chunks(chunks=chunks, embeddings=[[1.0, 0.0], [0.0, 1.0]]))
    sources = asyncio.run(store.similarity_search(query_embedding=[1.0, 0.0], top_k=1))

    assert sources == [
        SourceReference(
            document_id="doc_1",
            chunk_id="chunk_ai",
            content_preview="Gemini helps developers build AI applications.",
            filename="",
            page_number=None,
        )
    ]


def test_vector_store_rejects_mismatched_chunks_and_embeddings(tmp_path) -> None:
    store = VectorStore(
        persist_path=str(tmp_path / "chroma"),
        collection_name="test_chunks_mismatch",
    )
    chunks = [
        TextChunk(
            chunk_id="chunk_1",
            document_id="doc_1",
            content="Only one chunk.",
            index=0,
        )
    ]

    with pytest.raises(VectorStoreError, match="must match"):
        asyncio.run(store.add_chunks(chunks=chunks, embeddings=[]))


def test_vector_store_rejects_empty_query_embedding(tmp_path) -> None:
    store = VectorStore(
        persist_path=str(tmp_path / "chroma"),
        collection_name="test_chunks_empty_query",
    )

    with pytest.raises(VectorStoreError, match="cannot be empty"):
        asyncio.run(store.similarity_search(query_embedding=[]))
