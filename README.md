# tiny-a2a

Python Agent2Agent (A2A) Tiny Sample — minimal A2A SDK demo with weather agent and Mesop UI.

## Quick Start

### 1. Run the Weather Agent (A2A server)

```bash
cd tiny-a2a
uv sync
uv run python tiny-a2a/weather/main.py
# Server runs on http://127.0.0.1:6001
```

### 2. Run the A2A UI Frontend

```bash
cd ui
uv sync
uv run python main.py
# UI runs at http://0.0.0.0:12000 (set A2A_UI_HOST, A2A_UI_PORT to override)
```

**Environment:**
- `GOOGLE_API_KEY` — for Gemini/Vertex AI (or set `GOOGLE_GENAI_USE_VERTEXAI=true`)
- `A2A_UI_HOST` — default `0.0.0.0`
- `A2A_UI_PORT` — default `12000`
- `DEBUG_MODE` — set to `true` for hot reload

### 3. Pages

| Path | Description |
|------|-------------|
| `/` | Home |
| `/agents` | Agent list |
| `/conversation` | Conversation view |
| `/event_list` | Event list |
| `/task_list` | Task list |
| `/rag` | RAG Chat — DevOps/Kubernetes Q&A (requires RAG API) |
| `/settings` | Settings |

### 4. RAG Chat (DevOps/Kubernetes Q&A)

The RAG Chat page queries a Kubernetes RAG backend. To use it:

1. **Start the RAG API** (port 8000):

```bash
cd /path/to/RAG/kubernetes_rag
python -m uvicorn src.api:app --host 0.0.0.0 --port 8000
```

2. **Start the tiny-a2a UI** (port 12000):

```bash
cd ui
uv sync
uv run python main.py
```

3. **Open** `http://localhost:12000/rag`

- Set `RAG_API_URL` env var to override the default `http://localhost:8000`

## Structure

```
tiny-a2a/
├── tiny-a2a/weather/   # Weather A2A agent
├── ui/                # Mesop-based A2A UI (agents, conversation, tasks)
├── demo/helloworld/   # Minimal A2A client demo
└── main.py
```

## Dependencies

- `a2a-sdk` — Agent2Agent protocol
- `mesop` — UI framework
- `fastapi`, `uvicorn` — HTTP server
- `google-genai`, `google-adk` — Gemini / ADK integration
