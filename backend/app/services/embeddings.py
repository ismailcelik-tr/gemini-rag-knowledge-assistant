from __future__ import annotations

import asyncio
import logging
import time
from typing import Any, Optional

from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception

from app.core.config import get_settings


class EmbeddingServiceError(RuntimeError):
    pass


logger = logging.getLogger(__name__)


class EmbeddingService:
    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
        client: Optional[Any] = None,
        task_type: str = "SEMANTIC_SIMILARITY",
        batch_size: Optional[int] = None,
        batch_delay_seconds: Optional[float] = None,
    ) -> None:
        settings = get_settings()
        self.api_key = settings.gemini_api_key if api_key is None else api_key
        self.model_name = model_name or settings.gemini_embedding_model
        self.client = client
        self.task_type = task_type
        self.batch_size = batch_size or settings.gemini_embedding_batch_size
        self.batch_delay_seconds = (
            settings.gemini_embedding_batch_delay_seconds
            if batch_delay_seconds is None
            else batch_delay_seconds
        )

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        normalized_texts = [text.strip() for text in texts if text.strip()]
        if not normalized_texts:
            return []

        client = self.client or self._build_client()
        batches = self._batch_texts(normalized_texts)
        semaphore = asyncio.Semaphore(1)  # Process one batch at a time for quota safety

        async def _embed_with_semaphore(batch: list[str], index: int) -> list[list[float]]:
            async with semaphore:
                try:
                    # If delay is configured, wait here (though usually not needed with semaphore)
                    if self.batch_delay_seconds > 0 and index > 0:
                        await asyncio.sleep(self.batch_delay_seconds)

                    return await asyncio.to_thread(self._embed_batch, client, batch)
                except Exception as exc:
                    logger.error(f"Failed to embed batch {index + 1}/{len(batches)}: {str(exc)}")
                    raise EmbeddingServiceError(f"Gemini embedding request failed: {str(exc)}") from exc

        tasks = [_embed_with_semaphore(batch, i) for i, batch in enumerate(batches)]
        results = await asyncio.gather(*tasks)

        # Flatten results
        vectors = [v for batch_result in results for v in batch_result]

        if len(vectors) != len(normalized_texts):
            raise EmbeddingServiceError("Gemini embedding response count did not match input count.")

        return vectors

    async def embed_query(self, query: str) -> list[float]:
        embeddings = await self.embed_texts([query])
        if not embeddings:
            raise EmbeddingServiceError("Query text cannot be empty.")

        return embeddings[0]


    @retry(
        stop=stop_after_attempt(10),
        wait=wait_exponential(multiplier=2, min=4, max=60),
        retry=retry_if_exception(
            lambda e: "429" in str(e) or "RESOURCE_EXHAUSTED" in str(getattr(e, 'args', [])) or "Resource has been exhausted" in str(e)
        ),
        reraise=True,
    )
    def _embed_batch(self, client: Any, texts: list[str]) -> list[list[float]]:
        from google.genai import types

        response = client.models.embed_content(
            model=self.model_name,
            contents=texts,
            config=types.EmbedContentConfig(task_type=self.task_type),
        )

        embeddings = getattr(response, "embeddings", None)
        if embeddings is None:
            raise EmbeddingServiceError("Gemini embedding response did not include embeddings.")

        vectors = [list(embedding.values) for embedding in embeddings]
        if len(vectors) != len(texts):
            raise EmbeddingServiceError("Gemini embedding response count did not match input count.")

        return vectors

    def _batch_texts(self, texts: list[str]) -> list[list[str]]:
        return [
            texts[index : index + self.batch_size]
            for index in range(0, len(texts), self.batch_size)
        ]

    def _build_client(self) -> Any:
        if not self.api_key:
            raise EmbeddingServiceError("GEMINI_API_KEY is required to generate embeddings.")

        try:
            from google import genai

            return genai.Client(api_key=self.api_key)
        except Exception as exc:
            raise EmbeddingServiceError("Could not initialize Gemini client.") from exc
