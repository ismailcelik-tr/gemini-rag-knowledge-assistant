from app.models.chat import AskResponse


class RAGService:
    async def ask(self, question: str, top_k: int = 5) -> AskResponse:
        return AskResponse(
            answer=(
                "The RAG pipeline is scaffolded. Document retrieval and Gemini "
                "answer generation will be implemented in the next backend iteration."
            ),
            sources=[],
        )

