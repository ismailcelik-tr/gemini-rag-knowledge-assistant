from __future__ import annotations

from typing import Optional


class EmbeddingService:
    def __init__(self, api_key: Optional[str] = None) -> None:
        self.api_key = api_key

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError("Gemini embedding generation will be implemented next.")
