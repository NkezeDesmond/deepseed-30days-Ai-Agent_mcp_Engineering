# Day 3 — Memory Systems for AI Agents

## What I Built

Three layered memory systems that give an agent the ability to remember:

1. **Short-Term Memory** — in-context conversation history (sliding window)
2. **Long-Term Memory** — persistent JSON storage across sessions
3. **Episodic Memory** — timestamped episode logs with semantic search simulation

## Key Concepts

### Why Memory Matters
A stateless LLM call forgets everything after every response.
Memory transforms a chatbot into an **agent that learns and adapts**.

### Three Memory Types

| Type | Storage | Scope | Analogy |
|------|---------|-------|---------|
| Short-term | In-process list | One session | RAM |
| Long-term | JSON file on disk | Across sessions | Hard drive |
| Episodic | Timestamped JSONL log | Full history | Diary |

### Short-Term: Sliding Window
Keep the last N turns in context. Simple, effective, no storage needed.
Trade-off: old context is lost when the window fills up.

### Long-Term: Key-Value Store
Persist facts the agent decides are important (`REMEMBER: key = value`).
Loaded at startup, saved after every session. Survives process restarts.

### Episodic: Session Logs
Every conversation is appended as a complete episode with timestamp, summary, and outcome.
Enables: "What did we talk about last Tuesday?" style queries.

## Key Insight

> Memory architecture is a design choice, not a feature.
> Every agent needs to decide: *what to remember, for how long, and at what granularity.*

## Blockers / Questions

- Long-term memory with plain JSON doesn't scale — next step is vector embeddings for semantic retrieval
- Episodic search is keyword-based here; real systems use sentence-transformers or embedding APIs

## Files

- `memory.py` — All three memory classes
- `agent_with_memory.py` — ReAct agent wired to all three memory layers
- `app.py` — Streamlit UI showing memory state in real time
- `test_memory.py` — Test suite for all memory operations
