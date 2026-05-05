# Local Resume Guide

Use this after restarting the computer.

## Start Backend

```bash
cd /Users/ismailcelik/Desktop/gemini-rag-knowledge-assistant/backend
source .venv/bin/activate
uvicorn app.main:app --reload
```

Open:

- `http://127.0.0.1:8000/health`
- `http://127.0.0.1:8000/docs`

## If Virtualenv Is Missing

```bash
cd /Users/ismailcelik/Desktop/gemini-rag-knowledge-assistant/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## If `.env` Is Missing

```bash
cd /Users/ismailcelik/Desktop/gemini-rag-knowledge-assistant/backend
cp .env.example .env
```

Then edit `backend/.env` and add:

```env
GEMINI_API_KEY=your_real_key
```

## Run Tests

```bash
cd /Users/ismailcelik/Desktop/gemini-rag-knowledge-assistant/backend
./.venv/bin/python -m pytest
```

## Quick Live Test

```bash
curl http://127.0.0.1:8000/health

curl -X POST http://127.0.0.1:8000/documents/upload \
  -F "file=@../samples/example-document.md"

curl -X POST http://127.0.0.1:8000/chat/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"What is this project about?","top_k":3}'
```

