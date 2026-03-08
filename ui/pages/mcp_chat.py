"""MCP Chat page — interact with MCP tools via the HTTP bridge."""

import dataclasses
import json
import os

import httpx
import mesop as me

from components.header import header
from components.page_scaffold import page_frame, page_scaffold
from state.state import AppState


@me.stateclass
class MCPPageState:
    """MCP page state."""

    query: str = ""
    answer: str = ""
    loading: bool = False
    error: str = ""
    tool_calls: list = dataclasses.field(default_factory=list)
    tools: list = dataclasses.field(default_factory=list)
    tools_loaded: bool = False


def _get_mcp_url() -> str:
    return os.environ.get("MCP_API_URL", "http://localhost:8100")


# ---------------------------------------------------------------------------
# Event handlers
# ---------------------------------------------------------------------------

async def _fetch_tools(state: MCPPageState):
    """Load available MCP tools from the bridge."""
    mcp_url = _get_mcp_url()
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(f"{mcp_url}/tools")
            resp.raise_for_status()
            state.tools = resp.json()
    except Exception:
        state.tools = []
    state.tools_loaded = True


async def _do_chat(state: MCPPageState):
    """Send chat query to MCP bridge."""
    q = (state.query or "").strip()
    if not q:
        return

    state.loading = True
    state.error = ""
    state.answer = ""
    state.tool_calls = []

    mcp_url = _get_mcp_url()
    try:
        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.post(
                f"{mcp_url}/chat",
                json={"query": q},
            )
            resp.raise_for_status()
            data = resp.json()
            state.answer = data.get("answer") or ""
            state.tool_calls = data.get("tool_calls") or []
    except httpx.ConnectError:
        state.error = (
            f"Cannot connect to MCP bridge at {mcp_url}. "
            "Start: cd tiny-mcp && python mcp_http_bridge.py"
        )
    except httpx.HTTPStatusError as ex:
        body = (ex.response.text or "")[:200]
        state.error = f"MCP bridge error {ex.response.status_code}: {body}"
    except Exception as ex:
        state.error = str(ex)

    state.loading = False


async def on_send_mcp_query(e: me.InputEnterEvent):
    """Send MCP query on Enter."""
    yield
    state = me.state(MCPPageState)
    state.query = (e.value or state.query or "").strip()
    yield
    await _do_chat(state)
    yield


async def on_send_mcp_button(e: me.ClickEvent):
    """Send MCP query on button click."""
    yield
    state = me.state(MCPPageState)
    if not (state.query or "").strip():
        state.error = "Please enter a question."
        yield
        return
    await _do_chat(state)
    yield


def on_blur_query(e: me.InputBlurEvent):
    state = me.state(MCPPageState)
    state.query = e.value or ""


def on_input_query(e: me.InputEvent):
    state = me.state(MCPPageState)
    state.query = e.value or ""


async def on_refresh_tools(e: me.ClickEvent):
    """Refresh the list of available MCP tools."""
    yield
    state = me.state(MCPPageState)
    await _fetch_tools(state)
    yield


# ---------------------------------------------------------------------------
# Page renderer
# ---------------------------------------------------------------------------

def mcp_chat_page(app_state: AppState):
    """MCP Chat page — interact with MCP tools."""
    state = me.state(MCPPageState)

    with page_scaffold():
        with page_frame():
            with header("MCP Tools Chat", "build"):
                pass

            me.text(
                "Chat with MCP tool servers (time, weather, calculator, DevOps knowledge). "
                "Questions are routed through an LLM that can call MCP tools.",
                style=me.Style(
                    margin=me.Margin(bottom=8),
                    color=me.theme_var("on-surface-variant"),
                ),
            )
            me.text(
                f"Backend: {_get_mcp_url()}",
                style=me.Style(
                    margin=me.Margin(bottom=16),
                    font_size=12,
                    color=me.theme_var("outline"),
                ),
            )

            # ---- Chat input ----
            with me.box(
                style=me.Style(
                    display="flex",
                    flex_direction="row",
                    gap=8,
                    margin=me.Margin(bottom=16),
                ),
            ):
                me.input(
                    label="Ask anything (tools are used automatically)",
                    value=state.query,
                    on_blur=on_blur_query,
                    on_input=on_input_query,
                    on_enter=on_send_mcp_query,
                    style=me.Style(flex=1),
                )
                with me.content_button(
                    type="flat",
                    on_click=on_send_mcp_button,
                ):
                    me.icon("send")
                    me.text("Send")

            # ---- Loading ----
            if state.loading:
                with me.box(style=me.Style(margin=me.Margin(top=16))):
                    me.text("Querying MCP tools...")

            # ---- Error ----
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

            # ---- Tool calls trace ----
            if state.tool_calls:
                with me.box(
                    style=me.Style(
                        margin=me.Margin(top=16),
                        padding=me.Padding(12),
                        background=me.theme_var("surface-container-high"),
                        border_radius=8,
                    ),
                ):
                    me.text(
                        "Tool Calls:",
                        style=me.Style(
                            font_weight="bold",
                            margin=me.Margin(bottom=8),
                        ),
                    )
                    for i, tc in enumerate(state.tool_calls or []):
                        tool_name = tc.get("tool", "?") if isinstance(tc, dict) else "?"
                        tool_args = tc.get("arguments", {}) if isinstance(tc, dict) else {}
                        tool_result = tc.get("result", "") if isinstance(tc, dict) else ""

                        with me.box(
                            style=me.Style(
                                margin=me.Margin(bottom=8),
                                padding=me.Padding(8),
                                background=me.theme_var("surface-container"),
                                border_radius=4,
                            ),
                        ):
                            me.text(
                                f"{i + 1}. {tool_name}({json.dumps(tool_args, ensure_ascii=False)})",
                                style=me.Style(font_weight="bold", font_size=13),
                            )
                            if tool_result:
                                me.text(
                                    str(tool_result)[:300],
                                    style=me.Style(
                                        font_size=12,
                                        color=me.theme_var("on-surface-variant"),
                                        margin=me.Margin(top=4),
                                    ),
                                )

            # ---- Answer ----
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

            # ---- Available tools (collapsed at bottom) ----
            with me.box(
                style=me.Style(
                    margin=me.Margin(top=24),
                    padding=me.Padding(12),
                    border=me.Border.all(
                        me.BorderSide(width=1, color=me.theme_var("outline-variant"), style="solid")
                    ),
                    border_radius=8,
                ),
            ):
                with me.box(
                    style=me.Style(
                        display="flex",
                        flex_direction="row",
                        align_items="center",
                        gap=8,
                        margin=me.Margin(bottom=8),
                    ),
                ):
                    me.text(
                        "Available MCP Tools",
                        style=me.Style(font_weight="bold"),
                    )
                    with me.content_button(
                        type="flat",
                        on_click=on_refresh_tools,
                    ):
                        me.icon("refresh")
                        me.text("Refresh")
                if state.tools:
                    for t in state.tools:
                        name = t.get("name", "?") if isinstance(t, dict) else "?"
                        desc = t.get("description", "") if isinstance(t, dict) else ""
                        server = t.get("server", "") if isinstance(t, dict) else ""
                        me.text(
                            f"  {name} ({server}) — {desc}",
                            style=me.Style(font_size=13, margin=me.Margin(bottom=2)),
                        )
                else:
                    me.text(
                        "Tools will appear once the MCP bridge is running.",
                        style=me.Style(
                            font_size=12,
                            color=me.theme_var("outline"),
                        ),
                    )
