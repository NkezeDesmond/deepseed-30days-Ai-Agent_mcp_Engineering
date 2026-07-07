# 📚 Resources

> Curated books, papers, videos, and articles referenced throughout the 30-day sprint.
> Ordered by week and relevance.

---

## Week 1 — Agent Foundations

- **ReAct: Synergizing Reasoning and Acting in Language Models**
  - Type: Paper (Academic)
  - Why it matters: The conceptual foundation of every modern AI agent. Introduces the `Thought → Action → Observation` loop that Day 1 is built on.
  - Link: [https://arxiv.org/abs/2210.03629](https://arxiv.org/abs/2210.03629)

- **Building LLM-Powered Applications (Valentina Alto)**
  - Type: Book
  - Why it matters: Practical guide to constructing LLM pipelines, tool use, and prompt engineering patterns.
  - Link: [https://www.packtpub.com/product/building-llm-powered-applications/9781835462317](https://www.packtpub.com/product/building-llm-powered-applications/9781835462317)

- **Function Calling with Gemini API — Official Docs**
  - Type: Documentation
  - Why it matters: Explains how Gemini parses tool descriptions and schemas to select the correct function — directly relevant to Day 2.
  - Link: [https://ai.google.dev/gemini-api/docs/function-calling](https://ai.google.dev/gemini-api/docs/function-calling)

- **Pydantic v2 Documentation**
  - Type: Documentation
  - Why it matters: Pydantic schemas enforce strict input validation for agent tools, catching hallucinated arguments before runtime errors occur.
  - Link: [https://docs.pydantic.dev/latest/](https://docs.pydantic.dev/latest/)

- **Streamlit Documentation**
  - Type: Documentation / Tutorial
  - Why it matters: Used to build the Day 2 agent reasoning visualizer dashboard.
  - Link: [https://docs.streamlit.io/](https://docs.streamlit.io/)

- **Andrej Karpathy — "Intro to Large Language Models" (YouTube)**
  - Type: Video
  - Why it matters: Best 1-hour primer on how LLMs work internally — essential mental model before building on top of them.
  - Link: [https://www.youtube.com/watch?v=zjkBMFhNj_g](https://www.youtube.com/watch?v=zjkBMFhNj_g)

---

## Week 2 — Model Context Protocol (MCP)

- **Model Context Protocol — Official Specification**
  - Type: Specification / Documentation
  - Why it matters: The definitive reference for MCP — covers the protocol design, message formats, server/client architecture, and tool routing.
  - Link: [https://modelcontextprotocol.io/introduction](https://modelcontextprotocol.io/introduction)

- **MCP GitHub Repository (Anthropic)**
  - Type: Code / Reference
  - Why it matters: Official SDK implementations and example MCP servers to study and fork.
  - Link: [https://github.com/modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers)

- **Building Agents with Model Context Protocol (Anthropic Blog)**
  - Type: Article
  - Why it matters: High-level walkthrough of how MCP enables agents to interact with external systems in a standardised way.
  - Link: [https://www.anthropic.com/news/model-context-protocol](https://www.anthropic.com/news/model-context-protocol)

- **Designing Data-Intensive Applications (Martin Kleppmann)**
  - Type: Book
  - Why it matters: Core patterns (queues, streaming, reliability) that underpin production MCP server design.
  - Link: [https://dataintensive.net/](https://dataintensive.net/)

- **JSON-RPC 2.0 Specification**
  - Type: Specification
  - Why it matters: MCP is built on JSON-RPC; understanding it clarifies how MCP messages are structured and transported.
  - Link: [https://www.jsonrpc.org/specification](https://www.jsonrpc.org/specification)

---

## Week 3 — Production Patterns

- **LLM Observability with Langfuse**
  - Type: Documentation / Tool
  - Why it matters: Open-source LLM observability — traces, evals, and dashboards for monitoring agent reasoning in production.
  - Link: [https://langfuse.com/docs](https://langfuse.com/docs)

- **"Evaluating LLMs is a Minefield" (Lilian Weng)**
  - Type: Article / Blog Post
  - Why it matters: Thorough breakdown of the challenges in evaluating language model outputs — critical for Week 3 eval work.
  - Link: [https://lilianweng.github.io/posts/2023-07-10-inference/](https://lilianweng.github.io/posts/2024-02-05-human-data-quality/)

- **Prompt Injection and Agent Security (Simon Willison)**
  - Type: Article
  - Why it matters: Explains prompt injection attacks — the primary security threat when agents process external content.
  - Link: [https://simonwillison.net/2023/Apr/14/worst-case-prompt-injection/](https://simonwillison.net/2023/Apr/14/worst-case-prompt-injection/)

- **Reliable, Interpretable, and Steerable LLM Agents (DeepMind)**
  - Type: Paper
  - Why it matters: Research on making agents predictable, safe, and steerable — essential for production deployments.
  - Link: [https://arxiv.org/abs/2402.01469](https://arxiv.org/abs/2402.01469)

- **The 12-Factor App**
  - Type: Reference / Methodology
  - Why it matters: Timeless principles for building maintainable, scalable server-side applications — applies directly to MCP server design.
  - Link: [https://12factor.net/](https://12factor.net/)

---

## Week 4 — Capstone & Advanced Topics

- **"Agents" by Chip Huyen**
  - Type: Article / Online Book Chapter
  - Why it matters: Comprehensive survey of agent architectures, memory systems, tool use, and planning — great capstone reference.
  - Link: [https://huyenchip.com/2025/01/07/agents.html](https://huyenchip.com/2025/01/07/agents.html)

- **AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation**
  - Type: Paper
  - Why it matters: Influential multi-agent framework paper — useful for understanding patterns even when building custom systems.
  - Link: [https://arxiv.org/abs/2308.08155](https://arxiv.org/abs/2308.08155)

- **Software Engineering at Google (Winters, Manshreck, Wright)**
  - Type: Book (Free Online)
  - Why it matters: Best practices for code review, testing, and documentation — applies to shipping a polished capstone project.
  - Link: [https://abseil.io/resources/swe-book](https://abseil.io/resources/swe-book)

- **Google Gemini API — Full Reference**
  - Type: Documentation
  - Why it matters: Complete reference for all Gemini capabilities used throughout this sprint.
  - Link: [https://ai.google.dev/api](https://ai.google.dev/api)

---

## 🔖 Supplementary Reading

| Resource | Type | Link |
|----------|------|------|
| Attention Is All You Need | Paper | [arxiv.org/abs/1706.03762](https://arxiv.org/abs/1706.03762) |
| Chain-of-Thought Prompting Elicits Reasoning | Paper | [arxiv.org/abs/2201.11903](https://arxiv.org/abs/2201.11903) |
| Toolformer: LLMs Can Teach Themselves to Use Tools | Paper | [arxiv.org/abs/2302.04761](https://arxiv.org/abs/2302.04761) |
| Lilian Weng's Blog (lilianweng.github.io) | Blog | [lilianweng.github.io](https://lilianweng.github.io/) |
| Simon Willison's Weblog | Blog | [simonwillison.net](https://simonwillison.net/) |
| The Pragmatic Programmer (Hunt & Thomas) | Book | [pragprog.com](https://pragprog.com/titles/tpp20/the-pragmatic-programmer-20th-anniversary-edition/) |
