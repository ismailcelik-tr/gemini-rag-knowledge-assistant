from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        examples=["What is this document about?"],
    )
    top_k: int = Field(
        default=5,
        ge=1,
        le=10,
        description="Maximum number of relevant chunks to retrieve.",
    )


class SourceReference(BaseModel):
    document_id: str
    chunk_id: str
    content_preview: str
    filename: Optional[str] = None
    page_number: Optional[int] = None


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceReference] = Field(default_factory=list)
