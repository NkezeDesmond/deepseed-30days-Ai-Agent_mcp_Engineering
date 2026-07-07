# 🤖 30 Days of AI Agent & MCP Engineering

> **A structured 30-day deep-dive into building production-grade AI Agents and Model Context Protocol (MCP) systems — from scratch.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Powered by Gemini](https://img.shields.io/badge/Powered%20by-Gemini%20API-4285F4?logo=google)](https://ai.google.dev/)
[![Progress](https://img.shields.io/badge/Progress-Day%202%20of%2030-brightgreen)](#daily-log)

---

## 🎯 Mission

Build a **practical, ground-up understanding** of AI Agents and MCP-based engineering workflows by:

- Implementing core agent patterns (ReAct, tool use, memory) **without frameworks**
- Designing robust, typed tool systems that LLMs can reliably select and invoke
- Building towards a **capstone project** shipped by Week 4
- Keeping a daily learning log with honest reflections and blockers

---

## 🧠 What Is This?

This repository is a **30-day engineering sprint** structured across 4 weeks:

| Week | Focus | Theme |
|------|-------|-------|
| **Week 1** | Foundations | ReAct loops, tool design, memory, multi-agent basics |
| **Week 2** | MCP Deep Dive | Model Context Protocol, servers, clients, tool routing |
| **Week 3** | Production Patterns | Error handling, observability, evaluation, safety |
| **Week 4** | Capstone | End-to-end AI Agent system shipped and documented |

---

## 📁 Project Structure

```
deepseed-30days-Ai-Agent_mcp_Engineering/
│
├── 📄 README.md                  # This file — project overview & daily log
├── 📄 resources.md               # Books, papers, videos referenced
├── 📄 .env                       # API keys (never committed to git)
├── 📄 .gitignore
│
├── 📂 week1/
│   ├── 📂 day01/
│   │   └── code/
│   │       └── react_agent.py    # Bare-bones ReAct loop (no frameworks)
│   └── 📂 day02/
│       └── code/
│           ├── tools.py          # Sandboxed tool implementations
│           ├── schemas.py        # Pydantic input/output schemas
│           ├── agent.py          # Agent orchestration layer
│           ├── app.py            # Streamlit reasoning visualizer
│           └── test_tools.py     # Tool test suite
│
├── 📂 week2/                     # MCP Engineering (coming soon)
├── 📂 week3/                     # Production Patterns (coming soon)
├── 📂 week4/                     # Capstone Project (coming soon)
└── 📂 presentation-slides/       # Weekly slide decks
```

---

## ⚡ Quick Start

### 1. Clone & Enter the Repo

```bash
git clone <your-repo-url>
cd deepseed-30days-Ai-Agent_mcp_Engineering
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install google-generativeai pydantic streamlit requests python-dotenv
```

### 4. Configure Your API Key

Create a `.env` file (already done) and add your Gemini key:

```env
GEMINI_API_KEY=your_key_here
```

---

## 🚀 Running the Projects

### Day 1 — ReAct Loop from Scratch

```bash
python week1/day01/code/react_agent.py
```

Watch the agent reason step-by-step: `Thought → Action → Observation → Final Answer`

### Day 2 — Agent Tool Dashboard

```bash
streamlit run week1/day02/code/app.py
```

Opens an interactive browser UI where you can invoke the agent and visualize its full reasoning trace.

### Run Tests

```bash
pytest week1/day02/code/test_tools.py -v
```

---

## 📚 Curriculum Overview

<details>
<summary><strong>Week 1 — Agent Foundations</strong></summary>

| Day | Topic | Status |
|-----|-------|--------|
| 01 | ReAct loop from scratch — the conceptual core of all agents | ✅ Done |
| 02 | Tool design & function calling — schemas, descriptions, sandboxing | ✅ Done |
| 03 | Memory systems — short-term, long-term, episodic | ✅ Done |
| 04 | Multi-agent basics — orchestrators and sub-agents | 🔜 |
| 05 | Agent evaluation — metrics, traces, red-teaming | 🔜 |

</details>

<details>
<summary><strong>Week 2 — Model Context Protocol</strong></summary>

| Day | Topic | Status |
|-----|-------|--------|
| 06 | MCP specification deep-dive | 🔜 |
| 07 | Building an MCP server | 🔜 |
| 08 | MCP client integration | 🔜 |
| 09 | Tool routing and context management | 🔜 |
| 10 | MCP in production patterns | 🔜 |

</details>

<details>
<summary><strong>Week 3 — Production Patterns</strong></summary>

| Day | Topic | Status |
|-----|-------|--------|
| 11–15 | Observability, safety, error handling, scaling | 🔜 |

</details>

<details>
<summary><strong>Week 4 — Capstone</strong></summary>

| Day | Topic | Status |
|-----|-------|--------|
| 16–20 | End-to-end AI Agent system | 🔜 |

</details>

---

## 📅 Daily Log

| Date | Day | What I Built | Key Insight | Blocker |
|------|-----|--------------|-------------|---------|
| 2026-07-06 | Day 1 | Pure Python ReAct loop using Gemini API — `Thought → Action → Observation` cycle with regex-based tool parsing | The agent's "reasoning" emerges entirely from prompt structure; the loop is just string concatenation + LLM calls | Windows `UnicodeEncodeError` on emoji output — fixed by reconfiguring `sys.stdout` to UTF-8 |
| 2026-07-07 | Day 2 | Sandboxed tool suite (`read_file`, `write_file`, `run_python`, `search_web`) with Pydantic schemas + Streamlit dashboard | Docstring quality directly determines how reliably an LLM selects the correct tool; schema strictness prevents hallucinated arguments | DuckDuckGo scraping rate-limits (HTTP 202) — resolved with simulated fallback response |
| 2026-07-07 | Day 3 | Three-layer memory system: `ShortTermMemory` (sliding window), `LongTermMemory` (JSON on disk), `EpisodicMemory` (JSONL diary) + unified `AgentMemory` manager + REMEMBER/RECALL ReAct actions + Streamlit memory dashboard | Memory architecture is a design choice: what to remember, for how long, and at what granularity — each layer solves a different scope of forgetting | Plain JSON long-term memory won't scale — next step is vector embeddings for semantic retrieval |

---

## 🛠 Tools Built So Far

| Tool | Description | Schema |
|------|-------------|--------|
| `read_file(path)` | Safely reads a file with path traversal protection | `ReadFileInput` |
| `write_file(path, content)` | Writes content to a sandboxed path | `WriteFileInput` |
| `run_python(code)` | Executes Python in a restricted subprocess | `RunPythonInput` |
| `search_web(query)` | Scrapes DuckDuckGo with fallback simulation | `SearchWebInput` |
| `calculate(expression)` | Safe math evaluation | Built-in |
| `get_word_count(text)` | Returns word count of any text | Built-in |

---

## 💡 Key Concepts Learned

- **ReAct Pattern**: Reason → Act → Observe loop — the foundation of all modern agents
- **Tool Descriptions Matter**: The LLM reads docstrings to decide which tool to call; vague descriptions = wrong tool selection
- **Schema Strictness**: Pydantic schemas catch hallucinated arguments before they cause runtime errors
- **Sandboxing**: Production tools must prevent path traversal, code injection, and resource exhaustion

---

## 📖 Resources

See [`resources.md`](./resources.md) for all books, papers, and videos referenced throughout this sprint.

---

## 🤝 About

Built as part of the **Deepseed 30-Day AI Engineering Sprint**.

> *"The best way to understand agents is to build one from scratch — no frameworks, no magic."*

---

<p align="center">
  <strong>⭐ Star this repo if it helps you on your agent engineering journey!</strong>
</p>
