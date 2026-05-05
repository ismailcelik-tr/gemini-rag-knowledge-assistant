# Deployment

The backend is prepared for Docker-based deployment and future Google Cloud Run hosting.

## Local Docker

Create `backend/.env` first:

```bash
cd backend
cp .env.example .env
```

Build and run:

```bash
docker build -t gemini-rag-knowledge-assistant-backend .
docker run --env-file .env -p 8000:8000 gemini-rag-knowledge-assistant-backend
```

Or from the repository root:

```bash
docker compose up --build
```

## Cloud Run Direction

The intended deployment flow is:

1. Build the backend Docker image.
2. Push the image to Artifact Registry.
3. Deploy to Cloud Run.
4. Store `GEMINI_API_KEY` in Secret Manager.
5. Inject secrets and environment variables into the Cloud Run service.

Before production use, replace local ChromaDB persistence with a managed storage strategy such as Cloud SQL PostgreSQL with `pgvector`.

## Environment Variables

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
GEMINI_EMBEDDING_BATCH_SIZE=50
GEMINI_EMBEDDING_BATCH_DELAY_SECONDS=0
GEMINI_GENERATION_MODEL=gemini-2.5-flash
APP_NAME=Gemini RAG Knowledge Assistant
ENVIRONMENT=production
VECTOR_DB_PATH=./data/chroma
VECTOR_COLLECTION_NAME=knowledge_chunks
CHUNK_SIZE=16000
CHUNK_OVERLAP=1600
```
