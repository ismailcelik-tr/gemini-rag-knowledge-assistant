from __future__ import annotations

from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = Field(
        default="Gemini RAG Knowledge Assistant",
        validation_alias="APP_NAME",
    )
    environment: str = Field(default="development", validation_alias="ENVIRONMENT")
    gemini_api_key: Optional[str] = Field(default=None, validation_alias="GEMINI_API_KEY")
    gemini_embedding_model: str = Field(
        default="gemini-embedding-001",
        validation_alias="GEMINI_EMBEDDING_MODEL",
    )
    gemini_embedding_batch_size: int = Field(
        default=50,
        validation_alias="GEMINI_EMBEDDING_BATCH_SIZE",
        ge=1,
        le=100,
    )
    gemini_embedding_batch_delay_seconds: float = Field(
        default=0,
        validation_alias="GEMINI_EMBEDDING_BATCH_DELAY_SECONDS",
        ge=0,
    )
    gemini_generation_model: str = Field(
        default="gemini-2.5-flash",
        validation_alias="GEMINI_GENERATION_MODEL",
    )
    vector_db_path: str = Field(default="./data/chroma", validation_alias="VECTOR_DB_PATH")
    vector_collection_name: str = Field(
        default="knowledge_chunks",
        validation_alias="VECTOR_COLLECTION_NAME",
    )
    chunk_size: int = Field(default=16_000, validation_alias="CHUNK_SIZE", ge=1)
    chunk_overlap: int = Field(default=1_600, validation_alias="CHUNK_OVERLAP", ge=0)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
