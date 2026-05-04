from __future__ import annotations

import asyncio
from typing import Any, Optional

from app.core.config import get_settings


class EmbeddingServiceError(RuntimeError):
    pass


class EmbeddingService:
    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
        client: Optional[Any] = None,
        task_type: str = "SEMANTIC_SIMILARITY",
    ) -> None:
        settings = get_settings()
        self.api_key = api_key or settings.gemini_api_key
        self.model_name = model_name or settings.gemini_embedding_model
        self.client = client
        self.task_type = task_type

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        normalized_texts = [text.strip() for text in texts if text.strip()]
        if not normalized_texts:
            return []

        return await asyncio.to_thread(self._embed_texts_sync, normalized_texts)

    async def embed_query(self, query: str) -> list[float]:
        embeddings = await self.embed_texts([query])
        if not embeddings:
            raise EmbeddingServiceError("Query text cannot be empty.")

        return embeddings[0]

    def _embed_texts_sync(self, texts: list[str]) -> list[list[float]]:
        client = self.client or self._build_client()

        try:
            from google.genai import types

            response = client.models.embed_content(
                model=self.model_name,
                contents=texts,
                config=types.EmbedContentConfig(task_type=self.task_type),
            )
        except Exception as exc:
            raise EmbeddingServiceError("Gemini embedding request failed.") from exc

        embeddings = getattr(response, "embeddings", None)
        if embeddings is None:
            raise EmbeddingServiceError("Gemini embedding response did not include embeddings.")

        vectors = [list(embedding.values) for embedding in embeddings]
        if len(vectors) != len(texts):
            raise EmbeddingServiceError("Gemini embedding response count did not match input count.")

        return vectors

    def _build_client(self) -> Any:
        if not self.api_key:
            raise EmbeddingServiceError("GEMINI_API_KEY is required to generate embeddings.")

        try:
            from google import genai

            return genai.Client(api_key=self.api_key)
        except Exception as exc:
            raise EmbeddingServiceError("Could not initialize Gemini client.") from exc
