from fastapi import APIRouter

from app.models.chat import AskRequest, AskResponse
from app.services.rag_service import RAGService

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/ask", response_model=AskResponse)
async def ask_question(payload: AskRequest) -> AskResponse:
    rag_service = RAGService()
    return await rag_service.ask(question=payload.question, top_k=payload.top_k)

