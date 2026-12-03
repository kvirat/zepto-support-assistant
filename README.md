# Zepto Support Assistant

A retrieval-augmented support assistant for Zepto policies. The FastAPI service retrieves relevant passages from the policy documents in `support_assistant/docs/` using FAISS, then uses Groq to generate an answer.

## Project layout

- `main.py` — FastAPI application entry point.
- `support_assistant/src/` — document loading, embeddings, FAISS storage, and RAG search.
- `support_assistant/docs/` — policy documents used as the knowledge base.
- `support_assistant/requirements-api.txt` — pinned dependencies for the API deployment.
- `Dockerfile` — container definition for the FastAPI service.

## Run locally

Use Python 3.11 or newer. From the repository root, install the API dependencies and set your Groq API key:

```powershell
python -m pip install -r .\support_assistant\requirements-api.txt
$env:GROQ_API_KEY = "your-groq-api-key"
python -m uvicorn main:app --host 127.0.0.1 --port 7860
```

The first run downloads the `all-MiniLM-L6-v2` embedding model. If the FAISS index is missing, the application builds it from `support_assistant/docs/` and saves it under `support_assistant/faiss_store/`.

Do not commit API keys. For local development, set `GROQ_API_KEY` in your environment or in `support_assistant/.env`.

## API

- Health check: `GET http://127.0.0.1:7860/health`
- Interactive API documentation: `http://127.0.0.1:7860/docs`
- Ask a question: `POST http://127.0.0.1:7860/ask`

Example request:

```powershell
curl.exe -X POST http://127.0.0.1:7860/ask `
  -H "Content-Type: application/json" `
  -d '{"question":"What is the cancellation policy?"}'
```

Example response:

```json
{
  "answer": "The answer generated from the retrieved policy context."
}
```

## Build and run with Docker

Run these commands from the repository root. Set `GROQ_API_KEY` in your shell or deployment platform; do not bake it into the image.

```powershell
docker build -t zepto-support-assistant .
docker run --rm -p 7860:7860 `
  -e GROQ_API_KEY=$env:GROQ_API_KEY `
  zepto-support-assistant
```

The container also downloads the embedding model on first startup and builds the FAISS index if it is absent. The initial startup therefore needs internet access to download the model. To keep the generated index between container replacements, mount persistent storage at `/app/support_assistant/faiss_store`.
