"""
Day 3 — Memory-Enabled Agent Dashboard
========================================
Streamlit UI that shows all three memory layers updating in real time
as you chat with the agent.
"""

import os
import sys
from pathlib import Path

import streamlit as st

# Ensure the code directory is importable
sys.path.insert(0, os.path.dirname(__file__))

from memory import AgentMemory

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Day 3 — Agent Memory Dashboard",
    page_icon="🧠",
    layout="wide",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .main { background-color: #0f1117; }

    .memory-card {
        background: linear-gradient(135deg, #1a1d2e 0%, #16213e 100%);
        border: 1px solid #2d3561;
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 12px;
    }

    .memory-card h4 {
        color: #7c83fd;
        margin: 0 0 8px 0;
        font-size: 13px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    .fact-item {
        background: #0d1117;
        border-left: 3px solid #7c83fd;
        padding: 6px 12px;
        margin: 4px 0;
        border-radius: 0 6px 6px 0;
        font-family: monospace;
        font-size: 13px;
        color: #c9d1d9;
    }

    .episode-item {
        background: #0d1117;
        border-left: 3px solid #3fb950;
        padding: 6px 12px;
        margin: 4px 0;
        border-radius: 0 6px 6px 0;
        font-size: 13px;
        color: #c9d1d9;
    }

    .turn-user {
        background: #1a2233;
        border-radius: 8px;
        padding: 8px 14px;
        margin: 4px 0;
        color: #79c0ff;
        font-size: 14px;
    }

    .turn-assistant {
        background: #1e2a1e;
        border-radius: 8px;
        padding: 8px 14px;
        margin: 4px 0;
        color: #3fb950;
        font-size: 14px;
    }

    .badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }

    .badge-blue { background: #1c3a6e; color: #79c0ff; }
    .badge-green { background: #1c3a2a; color: #3fb950; }
    .badge-purple { background: #2a1a4e; color: #b392f0; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Session state init
# ---------------------------------------------------------------------------

if "agent_memory" not in st.session_state:
    st.session_state.agent_memory = AgentMemory(
        short_term_window=10,
        long_term_path="memory/long_term.json",
        episodic_path="memory/episodes.jsonl",
    )
    st.session_state.agent_memory.start_session()
    st.session_state.messages = []
    st.session_state.react_trace = []

agent_memory: AgentMemory = st.session_state.agent_memory

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.markdown("""
# 🧠 Day 3 — Memory-Enabled Agent Dashboard

**Week 1, Day 3** of the 30-Day AI Agent Engineering Sprint

Three memory layers working together: **Short-Term** (sliding window) · **Long-Term** (persistent facts) · **Episodic** (session history)
""")
st.divider()

# ---------------------------------------------------------------------------
# Layout: Chat | Memory State
# ---------------------------------------------------------------------------

chat_col, memory_col = st.columns([3, 2], gap="large")

# ---- MEMORY PANEL (right) ----
with memory_col:
    st.markdown("### Memory State")

    status = agent_memory.status()

    # Status badges
    st.markdown(f"""
    <div style="display:flex; gap:8px; flex-wrap:wrap; margin-bottom:16px;">
        <span class="badge badge-blue">Short-Term: {status['short_term_turns']} turns</span>
        <span class="badge badge-purple">Long-Term: {status['long_term_facts']} facts</span>
        <span class="badge badge-green">Episodes: {status['total_episodes']}</span>
    </div>
    """, unsafe_allow_html=True)

    # Short-Term Memory
    with st.expander("Short-Term Memory (Sliding Window)", expanded=True):
        history = agent_memory.short_term.get_history()
        if history:
            for turn in history:
                cls = "turn-user" if turn["role"] == "user" else "turn-assistant"
                label = "You" if turn["role"] == "user" else "Agent"
                st.markdown(
                    f'<div class="{cls}"><strong>{label}:</strong> {turn["content"][:120]}{"..." if len(turn["content"]) > 120 else ""}</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.caption("No turns yet.")

    # Long-Term Memory
    with st.expander("Long-Term Memory (Persistent Facts)", expanded=True):
        facts = agent_memory.long_term.all_facts()
        if facts:
            for k, v in facts.items():
                st.markdown(
                    f'<div class="fact-item"><strong>{k}</strong>: {v}</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.caption("No facts stored yet. Ask the agent to remember something.")

        # Manual fact entry
        with st.form("add_fact_form", clear_on_submit=True):
            c1, c2 = st.columns([1, 1])
            with c1:
                new_key = st.text_input("Key", placeholder="e.g. name")
            with c2:
                new_val = st.text_input("Value", placeholder="e.g. Alice")
            if st.form_submit_button("Store Fact"):
                if new_key and new_val:
                    agent_memory.remember_fact(new_key, new_val)
                    st.success(f"Stored: {new_key} = {new_val}")
                    st.rerun()

    # Episodic Memory
    with st.expander("Episodic Memory (Past Sessions)"):
        episodes = agent_memory.episodic.get_recent_episodes(n=5)
        if episodes:
            for ep in reversed(episodes):
                outcome_color = "#3fb950" if ep["outcome"] == "success" else "#f85149"
                st.markdown(
                    f'<div class="episode-item">'
                    f'<strong>{ep["session_id"]}</strong> — '
                    f'<span style="color:{outcome_color}">{ep["outcome"]}</span><br>'
                    f'<small>{ep.get("summary", "No summary")} | {len(ep["turns"])} turns</small>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.caption("No completed episodes yet.")

    st.divider()

    # Controls
    if st.button("Clear Short-Term Memory", use_container_width=True):
        agent_memory.short_term.clear()
        st.rerun()

    if st.button("End Session & Save Episode", use_container_width=True):
        agent_memory.end_session(
            summary="Session ended via dashboard.",
            outcome="success",
        )
        agent_memory.start_session()
        st.session_state.messages = []
        st.success("Session saved. New session started.")
        st.rerun()


# ---- CHAT PANEL (left) ----
with chat_col:
    st.markdown("### Chat with Memory-Enabled Agent")

    # Explain special commands
    with st.expander("Available Memory Commands", expanded=False):
        st.markdown("""
        The agent understands these special actions in its reasoning:

        | Action | Example | Effect |
        |--------|---------|--------|
        | `REMEMBER[key = value]` | `REMEMBER[name = Alice]` | Saves to long-term memory |
        | `RECALL[key]` | `RECALL[name]` | Retrieves from long-term memory |

        **Try asking:**
        - *"My name is Desmond, please remember that."*
        - *"What's my name?"* (after the agent remembers it)
        - *"Remember that I prefer Python over JavaScript"*
        - *"What programming language do I prefer?"*
        """)

    # Display chat history
    chat_container = st.container(height=420)
    with chat_container:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])
            if msg.get("trace"):
                with st.expander("Reasoning Trace"):
                    st.code(msg["trace"], language="text")

    # Input
    user_input = st.chat_input("Type your message...")

    if user_input:
        # Show user message immediately
        st.session_state.messages.append({"role": "user", "content": user_input})
        agent_memory.add_turn("user", user_input)

        # Run agent
        with st.spinner("Agent is thinking..."):
            try:
                # Import and run the ReAct loop
                from agent_with_memory import react_loop_with_memory
                answer = react_loop_with_memory(user_input, agent_memory, max_steps=5)
            except Exception as e:
                answer = f"[Error running agent: {e}]"

        # Record and display response
        agent_memory.add_turn("assistant", answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})
        st.rerun()
