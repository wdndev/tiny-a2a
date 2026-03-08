# RAG Chat — DevOps/Kubernetes Q&A

The RAG Chat page (`/rag`) lets users ask DevOps, CI/CD, Jenkins, Kubernetes, and infrastructure questions. Answers are grounded in the RAG knowledge base.

## Architecture

```
User (browser) → tiny-a2a UI (port 12000)
                      ↓ POST /query
              Kubernetes RAG API (port 8000)
                      ↓
              Chroma + Embedding + LLM
```

## How to Run

### 1. Start the RAG API

```bash
cd /path/to/RAG/kubernetes_rag
python -m uvicorn src.api:app --host 0.0.0.0 --port 8000
```

Ensure the RAG index is built (run `./scripts/run_full_rag.sh` or `python -m scripts.ingest_all --local-only` first).

### 2. Start the tiny-a2a UI

```bash
cd /path/to/tiny-a2a/ui
uv sync
uv run python main.py
```

### 3. Open RAG Chat

- URL: `http://localhost:12000/rag`
- Or use the "RAG Chat" item in the left sidebar

## Configuration

| Env Var | Default | Description |
|---------|---------|-------------|
| `RAG_API_URL` | `http://localhost:8000` | RAG API base URL |
| `A2A_UI_HOST` | `0.0.0.0` | UI bind host |
| `A2A_UI_PORT` | `12000` | UI port |

## API Contract

The UI sends:

```json
POST {RAG_API_URL}/query
{
  "query": "What is Kubernetes?",
  "top_k": 5,
  "generate_answer": true
}
```

Expected response:

```json
{
  "query": "...",
  "answer": "...",
  "documents": [...],
  "citations": [{"source": "...", "metadata": {...}}],
  "num_sources": 5
}
```

## Output Format (RAG-ready)

Answers and citations are displayed in a format suitable for:

- Copy-paste into RAG training data
- Export for ingestion into LangChain / LlamaIndex / Chroma

Each citation shows the source file or document path for traceability.
