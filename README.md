# Gemini RAG Knowledge Assistant

A production-oriented Retrieval-Augmented Generation assistant built with Gemini API, FastAPI, vector search, and Google Cloud-ready architecture.

## Features

- Document upload for PDF, TXT, and Markdown files
- Text extraction pipeline
- Chunking pipeline
- Embedding generation
- Vector similarity search
- Gemini-powered answer generation
- Source-based responses
- Dockerized backend
- Cloud Run deployment-ready structure

## Tech Stack

- Backend: Python, FastAPI
- AI: Gemini API with the current `google-genai` Python SDK
- Vector database: ChromaDB for the MVP
- Future production option: PostgreSQL with pgvector
- Deployment: Docker, Google Cloud Run
- Documentation: README and future architecture, API, and deployment docs

## Architecture

The backend is organized around clean service boundaries:

```text
Document Upload
-> Text Extraction
-> Chunking
-> Embedding
-> Vector Store
-> User Question
-> Similarity Search
-> Gemini Answer Generation
-> Answer + Sources
```

Initial implementation focuses on the FastAPI backend structure. The document ingestion and RAG services are scaffolded so each pipeline stage can be implemented and tested independently.

## Getting Started

### Backend Setup

Python 3.11 is recommended. The Docker image uses Python 3.11.

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

The API will be available at:

- Health check: `http://127.0.0.1:8000/health`
- Swagger UI: `http://127.0.0.1:8000/docs`

### Docker

```bash
cd backend
docker build -t gemini-rag-knowledge-assistant-backend .
docker run --env-file .env -p 8000:8000 gemini-rag-knowledge-assistant-backend
```

## Environment Variables

Create `backend/.env` from `backend/.env.example`.

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
GEMINI_GENERATION_MODEL=gemini-2.5-flash
APP_NAME=Gemini RAG Knowledge Assistant
ENVIRONMENT=development
VECTOR_DB_PATH=./data/chroma
VECTOR_COLLECTION_NAME=knowledge_chunks
```

Never commit real API keys or local secrets.

## API Documentation

### Health Check

```http
GET /health
```

Expected response:

```json
{
  "status": "ok",
  "service": "gemini-rag-knowledge-assistant"
}
```

### Document Upload

```http
POST /documents/upload
```

Accepts multipart form data with a `file` field. PDF, TXT, MD, and Markdown files are accepted. The backend extracts text, chunks the document, generates Gemini embeddings, stores the chunks in ChromaDB, and returns an `indexed` status. A valid `GEMINI_API_KEY` is required for live indexing.

### Ask Question

```http
POST /chat/ask
```

Accepts a JSON body with a `question` field. The backend embeds the question, retrieves relevant chunks from ChromaDB, and uses Gemini to generate a grounded answer with source references. A valid `GEMINI_API_KEY` is required for live embedding and answer generation.

## Deployment

The backend includes a Dockerfile designed for containerized local runs and future Google Cloud Run deployment. Cloud Run service configuration, secret management, and deployment commands will be documented after the backend MVP is complete.

## Roadmap

- Initialize FastAPI backend structure
- Add document upload and text extraction pipeline
- Add chunking and embedding services
- Add vector store integration with ChromaDB
- Implement RAG answer generation with Gemini
- Add Docker Compose and local development docs
- Add Google Cloud Run deployment guide
- Add frontend application after backend MVP

## CV Description After MVP

Gemini RAG Knowledge Assistant - Built a Retrieval-Augmented Generation assistant using Gemini API, FastAPI, ChromaDB, and Docker. Implemented document ingestion, chunking, vector-based semantic search, and citation-aware AI responses. Designed the project with a Cloud Run-ready architecture for production deployment.
