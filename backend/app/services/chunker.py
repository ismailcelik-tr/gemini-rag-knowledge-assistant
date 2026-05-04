from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:
    chunk_id: str
    document_id: str
    content: str
    index: int


class TextChunker:
    def split(self, document_id: str, text: str) -> list[TextChunk]:
        raise NotImplementedError("Chunking will be implemented in the ingestion pipeline.")
