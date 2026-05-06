from __future__ import annotations

import asyncio
import logging
from typing import Any, Optional

from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception

from app.core.config import get_settings
from app.models.chat import AskResponse, SourceReference
from app.services.embeddings import EmbeddingService, EmbeddingServiceError
from app.services.vector_store import VectorStore, VectorStoreError


class RAGServiceError(RuntimeError):
    pass


logger = logging.getLogger(__name__)


class GeminiAnswerGenerator:
    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
        client: Optional[Any] = None,
    ) -> None:
        settings = get_settings()
        self.api_key = api_key or settings.gemini_api_key
        self.model_name = model_name or settings.gemini_generation_model
        self.client = client

    async def generate_answer(self, question: str, sources: list[SourceReference]) -> str:
        if not sources:
            return "I could not find relevant context in the indexed documents."

        try:
            return await asyncio.to_thread(self._generate_answer_sync, question, sources)
        except Exception as exc:
            logger.error(f"Gemini answer generation failed after retries: {str(exc)}")
            raise RAGServiceError(f"Gemini answer generation failed: {str(exc)}") from exc

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception(
            lambda e: "429" in str(e) or "RESOURCE_EXHAUSTED" in str(getattr(e, 'args', [])) or "Resource has been exhausted" in str(e)
        ),
        reraise=True,
    )
    def _generate_answer_sync(self, question: str, sources: list[SourceReference]) -> str:
        client = self.client or self._build_client()
        prompt = self._build_prompt(question=question, sources=sources)

        from google.genai import types

        response = client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are a concise knowledge assistant. Answer only from the provided "
                    "context. If the context is insufficient, say that clearly. Include source "
                    "citations (e.g., 'according to document.pdf, page 5') when they support the answer."
                ),
                temperature=0.2,
            ),
        )

        answer = getattr(response, "text", "").strip()
        if not answer:
            raise RAGServiceError("Gemini answer generation returned an empty response.")

        return answer

    def _build_client(self) -> Any:
        if not self.api_key:
            raise RAGServiceError("GEMINI_API_KEY is required to generate answers.")

        try:
            from google import genai

            return genai.Client(api_key=self.api_key)
        except Exception as exc:
            raise RAGServiceError("Could not initialize Gemini client.") from exc

    def _build_prompt(self, question: str, sources: list[SourceReference]) -> str:
        context_parts = []
        for index, source in enumerate(sources):
            parts = [f"Source {index + 1}"]
            if source.filename:
                parts.append(f"filename: {source.filename}")
            if source.page_number:
                parts.append(f"page: {source.page_number}")
            parts.append(f"document_id: {source.document_id}")
            parts.append(f"chunk_id: {source.chunk_id}")
            parts.append(f"content: {source.content_preview}")
            context_parts.append("\n".join(parts))

        context = "\n\n".join(context_parts)

        return (
            "Use the following retrieved context to answer the user question.\n\n"
            f"Question:\n{question}\n\n"
            f"Retrieved context:\n{context}\n\n"
            "Answer with a short, helpful response and cite relevant filenames and page numbers."
        )


class RAGService:
    def __init__(
        self,
        embedding_service: Optional[EmbeddingService] = None,
        vector_store: Optional[VectorStore] = None,
        answer_generator: Optional[GeminiAnswerGenerator] = None,
    ) -> None:
        self.embedding_service = embedding_service or EmbeddingService()
        self.vector_store = vector_store or VectorStore()
        self.answer_generator = answer_generator or GeminiAnswerGenerator()

    async def ask(self, question: str, top_k: int = 5) -> AskResponse:
        try:
            query_embedding = await self.embedding_service.embed_query(question)
            sources = await self.vector_store.similarity_search(
                query_embedding=query_embedding,
                top_k=top_k,
            )
            answer = await self.answer_generator.generate_answer(
                question=question,
                sources=sources,
            )
        except (EmbeddingServiceError, VectorStoreError, RAGServiceError) as exc:
            raise RAGServiceError(str(exc)) from exc

        return AskResponse(answer=answer, sources=sources)
