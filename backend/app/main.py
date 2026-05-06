from __future__ import annotations

from fastapi import FastAPI

from app.api.routes_chat import router as chat_router
from app.api.routes_documents import router as documents_router
from app.core.config import get_settings
from app.core.logging import configure_logging

settings = get_settings()
configure_logging(settings.environment)

app = FastAPI(
    title=settings.app_name,
    description="A production-oriented RAG assistant powered by Gemini API.",
    version="0.1.0",
)

from fastapi.staticfiles import StaticFiles

app.include_router(documents_router)
app.include_router(chat_router)

@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "gemini-rag-knowledge-assistant",
    }


# Mount the static directory to serve the frontend UI
app.mount("/", StaticFiles(directory="app/static", html=True), name="static")
