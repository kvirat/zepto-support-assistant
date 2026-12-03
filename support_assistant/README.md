# Zepto Support Assistant

This package provides the retrieval-augmented generation (RAG) service used by the root FastAPI application. It retrieves passages from the policy files in `docs/` with FAISS and uses Groq to generate answers.

## Project files

- `src/data_loader.py` — loads supported text, PDF, DOCX, CSV, JSON, and Excel documents.
- `src/embeddings.py` — splits documents and creates embeddings with `all-MiniLM-L6-v2`.
- `src/vector_stors.py` — stores and searches vectors with FAISS.
- `src/search.py` — retrieves context and sends it to the Groq chat model.
- `docs/` — policy documents used as the knowledge base.
- `faiss_store/` — generated FAISS index and metadata files.
- `requirements-api.txt` — pinned dependencies for the FastAPI deployment.

## RAG flow

1. If the FAISS index is absent, `RagSearch` loads the documents from `docs/`.
2. Documents are split into chunks of **600 characters** with **60 characters of overlap**, prioritizing paragraph and line breaks.
3. `all-MiniLM-L6-v2` creates embeddings. FAISS stores them in `faiss_store/faiss_index.index`, with chunk text in `faiss_store/metadata.pkl`.
4. A question is embedded, and the closest chunks are retrieved and supplied to the Groq model for an answer.

The index is rebuilt if either index file is missing. Rebuild it after changing the policy documents or chunking settings.

## Configuration and running

Set `GROQ_API_KEY` in the environment or in `support_assistant/.env` for local development. Do not commit the key.

From the repository root, install the API dependencies and run the service:

```powershell
python -m pip install -r .\support_assistant\requirements-api.txt
$env:GROQ_API_KEY = "your-groq-api-key"
python -m uvicorn main:app --host 127.0.0.1 --port 7860
```

The first startup downloads the embedding model and may build the FAISS index, so it requires access to the model host. For Docker build and deployment instructions, see the [repository README](../README.md).

## API

- `GET /health` — health check.
- `POST /ask` — accepts a JSON question and returns an answer.
- `/docs` — interactive FastAPI documentation.

Example request:

```json
{
  "question": "What is the cancellation policy?"
}
```

Example response:

```json
{
  "answer": "The answer generated from the retrieved policy context."
}
```
