from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class DocumentStatus(str, Enum):
    ACCEPTED = "accepted"
    EXTRACTED = "extracted"
    INDEXED = "indexed"
    FAILED = "failed"


class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    chunks_created: int = Field(ge=0)
    status: DocumentStatus
    message: Optional[str] = None
