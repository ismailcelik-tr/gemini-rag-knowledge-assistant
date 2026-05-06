from __future__ import annotations

from dataclasses import dataclass
from uuid import uuid4


from typing import Optional


@dataclass(frozen=True)
class TextChunk:
    chunk_id: str
    document_id: str
    content: str
    index: int
    filename: Optional[str] = None
    page_number: Optional[int] = None


class TextChunker:
    def __init__(self, chunk_size: int = 16_000, chunk_overlap: int = 1_600) -> None:
        if chunk_size <= 0:
            raise ValueError("chunk_size must be greater than zero.")
        if chunk_overlap < 0:
            raise ValueError("chunk_overlap cannot be negative.")
        if chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size.")

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split(
        self,
        document_id: str,
        text: str,
        filename: Optional[str] = None,
        page_number: Optional[int] = None,
    ) -> list[TextChunk]:
        normalized_text = " ".join(text.split())
        if not normalized_text:
            return []

        chunks: list[TextChunk] = []
        start = 0
        index = 0

        while start < len(normalized_text):
            end = min(start + self.chunk_size, len(normalized_text))
            content = normalized_text[start:end].strip()

            if content:
                chunks.append(
                    TextChunk(
                        chunk_id=f"chunk_{uuid4().hex[:12]}",
                        document_id=document_id,
                        content=content,
                        index=index,
                        filename=filename,
                        page_number=page_number,
                    )
                )
                index += 1

            if end == len(normalized_text):
                break

            start = end - self.chunk_overlap

        return chunks
