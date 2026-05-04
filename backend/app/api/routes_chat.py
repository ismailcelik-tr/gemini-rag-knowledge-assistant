from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.models.chat import AskRequest, AskResponse
from app.services.rag_service import RAGService, RAGServiceError

router = APIRouter(prefix="/chat", tags=["chat"])


def get_rag_service() -> RAGService:
    return RAGService()


@router.post("/ask", response_model=AskResponse)
async def ask_question(
    payload: AskRequest,
    rag_service: Annotated[RAGService, Depends(get_rag_service)],
) -> AskResponse:
    try:
        return await rag_service.ask(question=payload.question, top_k=payload.top_k)
    except RAGServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
