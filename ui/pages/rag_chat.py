"""RAG Chat page - query DevOps/Kubernetes RAG backend."""

import dataclasses
import os

import httpx
import mesop as me

from components.header import header
from components.page_scaffold import page_frame, page_scaffold
from state.state import AppState


@me.stateclass
class RAGPageState:
    """RAG page state."""

    query: str = ""
    answer: str = ""
    loading: bool = False
    error: str = ""
    citations: list = dataclasses.field(default_factory=list)


async def on_send_rag_query(e: me.InputEnterEvent):
    """Send RAG query on Enter."""
    yield
    state = me.state(RAGPageState)
    # Use e.value if present, else state.query (in case event lacks value)
    q = (e.value or state.query or "").strip()
    if not q:
        yield
        return
    state.query = q
    state.loading = True
    state.error = ""
    state.answer = ""
    yield

    rag_url = os.environ.get("RAG_API_URL", "http://localhost:8000")
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(
                f"{rag_url}/query",
                json={
                    "query": q,
                    "top_k": 5,
                    "generate_answer": True,
                },
            )
            resp.raise_for_status()
            data = resp.json()
            state.answer = data.get("answer") or ""
            state.citations = data.get("citations") or []
    except httpx.ConnectError:
        state.error = (
            f"Cannot connect to RAG API at {rag_url}. "
            "Start: cd kubernetes_rag && python -m uvicorn src.api:app --port 8000"
        )
        state.answer = ""
        state.citations = []
    except httpx.HTTPStatusError as ex:
        if ex.response.status_code == 404:
            state.error = "No documents found. Run: cd kubernetes_rag && python -m scripts.ingest_all --local-only"
        else:
            state.error = f"RAG API error {ex.response.status_code}: {(ex.response.text or '')[:150]}"
        state.answer = ""
        state.citations = []
    except Exception as ex:
        state.error = str(ex)
        state.answer = ""
        state.citations = []
    state.loading = False
    yield


async def on_send_rag_button(e: me.ClickEvent):
    """Send RAG query on button click."""
    yield
    rag_state = me.state(RAGPageState)
    q = (rag_state.query or "").strip()
    if not q:
        rag_state.error = "Please enter a question."
        yield
        return
    rag_state.loading = True
    rag_state.error = ""
    rag_state.answer = ""
    yield

    rag_url = os.environ.get("RAG_API_URL", "http://localhost:8000")
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(
                f"{rag_url}/query",
                json={"query": q, "top_k": 5, "generate_answer": True},
            )
            resp.raise_for_status()
            data = resp.json()
            rag_state.answer = data.get("answer") or ""
            rag_state.citations = data.get("citations") or []
    except httpx.ConnectError:
        rag_state.error = (
            "Cannot connect to RAG API. Start: python -m uvicorn src.api:app --port 8000"
        )
        rag_state.answer = ""
        rag_state.citations = []
    except httpx.HTTPStatusError as ex:
        if ex.response.status_code == 404:
            rag_state.error = "No documents found. Run: python -m scripts.ingest_all --local-only"
        else:
            rag_state.error = f"RAG API error {ex.response.status_code}"
        rag_state.answer = ""
        rag_state.citations = []
    except Exception as ex:
        rag_state.error = str(ex)
        rag_state.answer = ""
        rag_state.citations = []
    rag_state.loading = False
    yield


def on_blur_query(e: me.InputBlurEvent):
    """Capture query input on blur."""
    state = me.state(RAGPageState)
    state.query = e.value or ""


def on_input_query(e: me.InputEvent):
    """Capture query as user types (so Send works without blur)."""
    state = me.state(RAGPageState)
    state.query = e.value or ""


def _get_rag_url() -> str:
    return os.environ.get("RAG_API_URL", "http://localhost:8000")


def _citation_source(c) -> str:
    """Extract display string from citation (API returns CitationResponse or dict)."""
    if isinstance(c, dict):
        meta = c.get("metadata") or {}
        src = c.get("source") or c.get("filename") or meta.get("source", "—")
    else:
        src = getattr(c, "source", None) or getattr(c, "filename", "—")
    if isinstance(src, str) and len(src) > 80:
        src = src.split("/")[-1] if "/" in src else src[:80] + "..."
    return src or "—"


def rag_chat_page(app_state: AppState):
    """RAG Chat page - DevOps/Kubernetes Q&A."""
    state = me.state(RAGPageState)
    with page_scaffold():
        with page_frame():
            with header("DevOps / Kubernetes RAG", "psychology"):
                pass

            me.text(
                "Ask DevOps, CI/CD, Jenkins, Kubernetes, or infrastructure questions. "
                "Answers are grounded in the RAG knowledge base.",
                style=me.Style(
                    margin=me.Margin(bottom=8),
                    color=me.theme_var("on-surface-variant"),
                ),
            )
            me.text(
                f"Backend: {_get_rag_url()}",
                style=me.Style(
                    margin=me.Margin(bottom=16),
                    font_size=12,
                    color=me.theme_var("outline"),
                ),
            )

            with me.box(
                style=me.Style(
                    display="flex",
                    flex_direction="row",
                    gap=8,
                    margin=me.Margin(bottom=16),
                ),
            ):
                me.input(
                    label="Your question",
                    value=state.query,
                    on_blur=on_blur_query,
                    on_input=on_input_query,
                    on_enter=on_send_rag_query,
                    style=me.Style(flex=1),
                )
                with me.content_button(
                    type="flat",
                    on_click=on_send_rag_button,
                ):
                    me.icon("send")
                    me.text("Send")

            if state.loading:
                with me.box(style=me.Style(margin=me.Margin(top=16))):
                    me.text("Searching and generating answer...")

            if state.error:
                with me.box(
                    style=me.Style(
                        margin=me.Margin(top=16),
                        padding=me.Padding(12),
                        background="#ffebee",
                        border_radius=8,
                    ),
                ):
                    me.text(f"Error: {state.error}")

            if state.answer:
                with me.box(
                    style=me.Style(
                        margin=me.Margin(top=16),
                        padding=me.Padding(16),
                        background=me.theme_var("surface-container"),
                        border_radius=8,
                    ),
                ):
                    me.text("Answer:", style=me.Style(font_weight="bold"))
                    me.markdown(state.answer or "")

                if state.citations:
                    with me.box(
                        style=me.Style(
                            margin=me.Margin(top=12),
                            padding=me.Padding(12),
                        ),
                    ):
                        me.text(
                            "Sources:",
                            style=me.Style(font_weight="bold", margin=me.Margin(bottom=8)),
                        )
                        for i, c in enumerate((state.citations or [])[:5], 1):
                            me.text(f"  {i}. {_citation_source(c)}")
