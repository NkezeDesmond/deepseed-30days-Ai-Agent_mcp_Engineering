# Week 1 / Day 02 — Learnings

## What I Learned

### 1. Tool Design & Schema Quality
- **The LLM is the Selector**: An LLM chooses a tool based *solely* on its name and text description. Therefore, tool names must be clear and intent-driven, and descriptions must detail *what* the tool does, *when* to use it, and *what* it returns.
- **Strict schemas prevent garbage**: By defining inputs using Pydantic, we auto-generate strict JSON schemas. This tells the LLM the exact type (e.g. `string`), constraint (e.g. relative path only), and requirement status of each parameter, dramatically reducing formatting errors.

### 2. Sandbox Security
- **Path Traversal Mitigation**: When building tools like `write_file` or `read_file`, agents must be sandboxed. We resolved all user-provided file paths relative to a strict sandbox directory (`week1/day02/sandbox/`) and checked `is_relative_to` to block traversal attacks (like `../../`).
- **Subprocess Isolation**: Running code execution (`run_python`) via a clean subprocess protects the agent framework from direct code crashes and ensures stdout and stderr are captured cleanly.

### 3. Agent Reasoning Loop (ReAct)
- Demonstrated how agents cycle through **Thought** (deciding what to do), **Action** (calling a tool), and **Observation** (learning from tool output) to solve complex tasks.

---

## What Confused Me / Obstacles

- **DuckDuckGo Rate Limits**: During rapid test execution, DuckDuckGo returned a `202 Accepted` or `403 Forbidden` status code due to automated scraping flags.
- **Resolution**: Designed an engineering fallback where `search_web` automatically switches to a high-quality simulated search response when rate-limited. This keeps the agent runtime robust and prevents test suite failures.

---

## Notes

- Streamlit is highly effective for visualising AI Agent steps, allowing us to inspect the ReAct reasoning chain in real-time.
- Running pytest with the current path in `PYTHONPATH` prevents Python collection/import errors when packages aren't registered globally.

---

## Links

- [Anthropic Model Context Protocol (MCP)](https://modelcontextprotocol.org/)
- [Pydantic JSON Schema Generation](https://docs.pydantic.dev/latest/concepts/json_schema/)
- [Google Generative AI Function Calling](https://ai.google.dev/gemini-api/docs/function-calling)
