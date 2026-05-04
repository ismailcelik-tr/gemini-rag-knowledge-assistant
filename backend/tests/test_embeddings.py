import asyncio
from dataclasses import dataclass

import pytest

from app.services.embeddings import EmbeddingService, EmbeddingServiceError


@dataclass
class FakeEmbedding:
    values: list[float]


@dataclass
class FakeEmbeddingResponse:
    embeddings: list[FakeEmbedding]


class FakeModels:
    def __init__(self) -> None:
        self.last_request: dict[str, object] = {}

    def embed_content(self, model: str, contents: list[str], config: object) -> FakeEmbeddingResponse:
        self.last_request = {
            "model": model,
            "contents": contents,
            "config": config,
        }
        return FakeEmbeddingResponse(
            embeddings=[FakeEmbedding(values=[float(index), 1.0]) for index, _ in enumerate(contents)]
        )


class FakeClient:
    def __init__(self) -> None:
        self.models = FakeModels()


def test_embedding_service_uses_configured_client() -> None:
    client = FakeClient()
    service = EmbeddingService(
        api_key="test-key",
        model_name="gemini-embedding-001",
        client=client,
    )

    embeddings = asyncio.run(service.embed_texts(["hello", "world"]))

    assert embeddings == [[0.0, 1.0], [1.0, 1.0]]
    assert client.models.last_request["model"] == "gemini-embedding-001"
    assert client.models.last_request["contents"] == ["hello", "world"]


def test_embedding_service_skips_blank_texts() -> None:
    client = FakeClient()
    service = EmbeddingService(api_key="test-key", client=client)

    embeddings = asyncio.run(service.embed_texts(["hello", " ", "world"]))

    assert embeddings == [[0.0, 1.0], [1.0, 1.0]]
    assert client.models.last_request["contents"] == ["hello", "world"]


def test_embedding_service_requires_api_key_without_injected_client() -> None:
    service = EmbeddingService(api_key=None)

    with pytest.raises(EmbeddingServiceError, match="GEMINI_API_KEY"):
        asyncio.run(service.embed_texts(["hello"]))
