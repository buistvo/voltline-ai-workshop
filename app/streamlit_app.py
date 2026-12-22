"""Voltline playground: chat with your own agent.

    uv run python -m voltline app

Pick the exercise whose `build_agent` you want to try. The chat keeps memory per session,
shows every tool call, and handles refund-approval interrupts from exercise 03.
"""

from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage  # noqa: E402
from langgraph.checkpoint.memory import InMemorySaver  # noqa: E402
from langgraph.types import Command  # noqa: E402

from voltline.config import get_settings  # noqa: E402
from voltline.models import missing_key  # noqa: E402
from voltline.models import get_model  # noqa: E402
from voltline.observability import run_config  # noqa: E402
from voltline.testing import load_exercise  # noqa: E402

AGENTS = {
    "Exercise 02: tool-calling agent": "ex02_tool_calling_agent.agent",
    "Exercise 03: agent with hooks": "ex03_tool_hooks.agent",
}

st.set_page_config(page_title="Voltline Playground", page_icon="⚡", layout="wide")


def reset():
    st.session_state.thread_id = uuid.uuid4().hex
    st.session_state.checkpointer = InMemorySaver()
    st.session_state.pop("graph_key", None)


if "thread_id" not in st.session_state:
    reset()

with st.sidebar:
    st.title("⚡ Voltline")
    agent_label = st.selectbox("Agent", list(AGENTS))
    show_tools = st.toggle("Show tool calls", value=True)
    if st.button("New conversation", use_container_width=True):
        reset()
        st.rerun()
    st.caption(f"Langfuse session: `pg-{st.session_state.thread_id[:8]}`")
    if not get_settings().has_langfuse:
        st.warning("Langfuse keys not set: tracing is off.")
    st.divider()
    st.markdown(
        "**Try:**\n- Where is my order VL-10042?\n- My email is elena.petrou@example.gr, what did I order?\n"
        "- I'm C-1001, my laptop VL-10042 is broken, refund €1299"
    )

if key := missing_key():
    st.error(f"{key} is not set. Copy .env.example to .env and add your key.")
    st.stop()

graph_key = agent_label
if st.session_state.get("graph_key") != graph_key:
    try:
        module = load_exercise(AGENTS[agent_label])
        st.session_state.graph = module.build_agent(model=get_model(), checkpointer=st.session_state.checkpointer)
        st.session_state.graph_key = graph_key
    except NotImplementedError as exc:
        st.info(f"Not implemented yet: {exc}")
        st.stop()
    except ModuleNotFoundError:
        st.info("This exercise hasn't been released yet.")
        st.stop()

graph = st.session_state.graph
config = run_config(
    session_id=f"pg-{st.session_state.thread_id[:8]}",
    tags=["playground", AGENTS[agent_label]],
    thread_id=st.session_state.thread_id,
)

# --- render history --------------------------------------------------------------------
state = graph.get_state(config)
messages = state.values.get("messages", []) if state and state.values else []
for m in messages:
    if isinstance(m, HumanMessage):
        st.chat_message("user").write(m.content)
    elif isinstance(m, AIMessage):
        if m.text:
            st.chat_message("assistant").write(m.text)
        if show_tools:
            for tc in m.tool_calls:
                with st.expander(f"🔧 {tc['name']}({json.dumps(tc['args'])[:80]})"):
                    st.json(tc["args"])
    elif isinstance(m, ToolMessage) and show_tools:
        icon = "⛔" if m.status == "error" else "📦"
        with st.expander(f"{icon} result of {m.name}"):
            st.code(str(m.content)[:5000])

# --- pending human approval ------------------------------------------------------------
pending = [i for task in (state.tasks if state else []) for i in task.interrupts]
if pending:
    payload = pending[0].value
    with st.chat_message("assistant", avatar="🛂"):
        st.warning("Supervisor approval needed")
        st.json(payload)
        c1, c2 = st.columns(2)
        decision = None
        if c1.button("✅ Approve", use_container_width=True):
            decision = {"approved": True, "approver": "playground"}
        if c2.button("❌ Reject", use_container_width=True):
            decision = {"approved": False, "approver": "playground"}
    if decision is not None:
        with st.spinner("Resuming..."):
            graph.invoke(Command(resume=decision), config)
        st.rerun()
    st.stop()

# --- new user message ------------------------------------------------------------------
if prompt := st.chat_input("Ask the Voltline assistant..."):
    st.chat_message("user").write(prompt)
    with st.spinner("Thinking..."):
        try:
            graph.invoke({"messages": [HumanMessage(prompt)]}, config)
        except Exception as exc:  # noqa: BLE001
            st.exception(exc)
            st.stop()
    st.rerun()
