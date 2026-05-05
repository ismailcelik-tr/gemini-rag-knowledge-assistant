# Architecture

Gemini RAG Knowledge Assistant is a backend-first Retrieval-Augmented Generation application.

## Core Flow

```text
Document Upload
-> Text Extraction
-> Chunking
-> Gemini Embedding
-> ChromaDB Vector Store
-> User Question
-> Query Embedding
-> Similarity Search
-> Gemini Answer Generation
-> Answer + Sources
```

## Backend Modules

- `app/main.py`: FastAPI app factory surface, router registration, and health check.
- `app/core/config.py`: environment-driven settings with `pydantic-settings`.
- `app/api/`: HTTP route handlers.
- `app/models/`: request and response schemas.
- `app/services/document_loader.py`: PDF, TXT, and Markdown text extraction.
- `app/services/chunker.py`: text chunking.
- `app/services/embeddings.py`: Gemini embedding generation.
- `app/services/vector_store.py`: ChromaDB persistence and similarity search.
- `app/services/rag_service.py`: retrieval orchestration and Gemini answer generation.

## Storage

The MVP uses local persistent ChromaDB storage at `VECTOR_DB_PATH`.

For production, the intended upgrade path is:

- PostgreSQL with `pgvector` for relational metadata and vector search.
- Google Cloud SQL for managed PostgreSQL.
- Cloud Storage for uploaded source documents if file retention is added.

## Deployment Shape

The backend is containerized and designed to run on Google Cloud Run:

- Stateless FastAPI container.
- Secrets supplied through environment variables.
- Persistent vector storage replaced with a managed production option before serious deployment.

