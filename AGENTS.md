# Project Notes for Codex

This repository is a backend-first portfolio project for a production-oriented Gemini RAG assistant.

## Current Direction

- Keep the backend simple, readable, and production-oriented.
- Prioritize the RAG pipeline before building any frontend.
- Do not commit secrets, local `.env` files, virtualenvs, or Chroma data.
- Prefer small commits that map to portfolio-readable engineering milestones.

## Local Resume Checklist

After restarting the computer, resume the project with:

```bash
cd /Users/ismailcelik/Desktop/gemini-rag-knowledge-assistant/backend
source .venv/bin/activate
uvicorn app.main:app --reload
```

Then open:

- Health: `http://127.0.0.1:8000/health`
- Swagger: `http://127.0.0.1:8000/docs`
  1
  If `.env` does not exist yet:

```bash
cp .env.example .env
```

Add a real `GEMINI_API_KEY` to test live indexing and answer generation.

## Test Command

```bash
cd /Users/ismailcelik/Desktop/gemini-rag-knowledge-assistant/backend
./.venv/bin/python -m pytest
```

## Next Engineering Priorities

- Add stronger error handling around Gemini and Chroma failures.
- Improve source citation quality by returning full source metadata.
- Add API and deployment documentation as the backend stabilizes.
- Add Cloud Run deployment steps after Docker support is verified.
- Keep frontend work for a later phase.
