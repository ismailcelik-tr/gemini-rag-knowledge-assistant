# API Documentation

Base URL for local development:

```text
http://127.0.0.1:8000
```

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## Health Check

```http
GET /health
```

Response:

```json
{
  "status": "ok",
  "service": "gemini-rag-knowledge-assistant"
}
```

## Upload Document

```http
POST /documents/upload
```

Multipart form data:

- `file`: PDF, TXT, MD, or Markdown document.

Example:

```bash
curl -X POST http://127.0.0.1:8000/documents/upload \
  -F "file=@samples/example-document.md"
```

Response:

```json
{
  "document_id": "doc_123",
  "filename": "example-document.md",
  "chunks_created": 3,
  "status": "indexed",
  "message": "Document indexed successfully."
}
```

Live indexing requires `GEMINI_API_KEY`.

## Ask Question

```http
POST /chat/ask
```

Request:

```json
{
  "question": "What is this document about?",
  "top_k": 5
}
```

Example:

```bash
curl -X POST http://127.0.0.1:8000/chat/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"What is this document about?","top_k":3}'
```

Response:

```json
{
  "answer": "The document explains...",
  "sources": [
    {
      "document_id": "doc_123",
      "chunk_id": "chunk_5",
      "content_preview": "Relevant extracted content..."
    }
  ]
}
```

