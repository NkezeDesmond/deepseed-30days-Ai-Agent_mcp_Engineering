"""
Day 3 — Agent with Memory
==========================
A ReAct-style agent that uses all three memory layers:
  - Short-term  → conversation context injected into every prompt
  - Long-term   → agent can store/recall facts with REMEMBER / RECALL actions
  - Episodic    → each session is logged as a complete episode
"""

import os
import re
import sys
from dotenv import load_dotenv

# Fix Windows console encoding
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
if sys.stderr.encoding != "utf-8":
    sys.stderr.reconfigure(encoding="utf-8")

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "../../../.env"))

import google.generativeai as genai
from memory import AgentMemory

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env")

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

# ---------------------------------------------------------------------------
# System prompt — teaches the agent how to use its memory
# ---------------------------------------------------------------------------

SYSTEM_PROMPT_TEMPLATE = """You are a memory-enabled AI assistant running a ReAct loop.
You have access to three types of memory and four special actions.

MEMORY ACTIONS:
  REMEMBER[key = value]     → store a fact in long-term memory
  RECALL[key]               → retrieve a fact from long-term memory
  Thought: <reasoning>      → think about what to do next
  Final Answer: <answer>    → end the loop with your response

RULES:
  - Always start with a Thought.
  - Use REMEMBER to save any user preferences, names, or important facts.
  - Use RECALL before answering questions about past facts.
  - Refer to [Recent Conversation] context below before asking for info already given.
  - End EVERY response with either another action or Final Answer.

{memory_context}

Current user message: {user_input}
"""

# ---------------------------------------------------------------------------
# Tool handlers
# ---------------------------------------------------------------------------

def handle_remember(agent_memory: AgentMemory, expression: str) -> str:
    """Parse 'key = value' and store in long-term memory."""
    parts = expression.split("=", 1)
    if len(parts) != 2:
        return "ERROR: REMEMBER format is 'REMEMBER[key = value]'"
    key = parts[0].strip()
    value = parts[1].strip()
    agent_memory.remember_fact(key, value)
    return f"Stored in long-term memory: '{key}' = '{value}'"


def handle_recall(agent_memory: AgentMemory, key: str) -> str:
    """Retrieve a fact from long-term memory."""
    key = key.strip()
    value = agent_memory.recall_fact(key)
    if value is not None:
        return f"Long-term memory for '{key}': {value}"
    return f"No fact found in long-term memory for key: '{key}'"


# ---------------------------------------------------------------------------
# ReAct loop with memory
# ---------------------------------------------------------------------------

def react_loop_with_memory(
    user_input: str,
    agent_memory: AgentMemory,
    max_steps: int = 6,
) -> str:
    """
    Run the ReAct loop for a single user message.
    Memory context is injected into every prompt.
    """

    # Build the initial prompt with memory context injected
    prompt = SYSTEM_PROMPT_TEMPLATE.format(
        memory_context=agent_memory.get_prompt_context(),
        user_input=user_input,
    )

    print("\n" + "=" * 60)
    print(f"[USER]: {user_input}")
    print("=" * 60)

    trajectory = ""
    final_answer = None

    for step in range(1, max_steps + 1):
        full_prompt = prompt + trajectory

        # Call Gemini
        response = model.generate_content(full_prompt)
        output = response.text.strip()

        print(f"\n[Step {step}]")
        print(output)

        trajectory += f"\n{output}"

        # Check for Final Answer
        final_match = re.search(r"Final Answer:\s*(.+)", output, re.DOTALL)
        if final_match:
            final_answer = final_match.group(1).strip()
            break

        # Check for REMEMBER action
        remember_match = re.search(r"REMEMBER\[(.+?)\]", output, re.DOTALL)
        if remember_match:
            observation = handle_remember(agent_memory, remember_match.group(1))
            print(f"[Observation]: {observation}")
            trajectory += f"\nObservation: {observation}"
            continue

        # Check for RECALL action
        recall_match = re.search(r"RECALL\[(.+?)\]", output, re.DOTALL)
        if recall_match:
            observation = handle_recall(agent_memory, recall_match.group(1))
            print(f"[Observation]: {observation}")
            trajectory += f"\nObservation: {observation}"
            continue

    if not final_answer:
        final_answer = "I reached the step limit without a final answer."

    print("\n" + "=" * 60)
    print(f"[FINAL ANSWER]: {final_answer}")
    print("=" * 60)

    return final_answer


# ---------------------------------------------------------------------------
# Interactive CLI session
# ---------------------------------------------------------------------------

def run_session():
    """Run an interactive multi-turn session with memory."""
    agent_memory = AgentMemory(
        short_term_window=10,
        long_term_path="memory/long_term.json",
        episodic_path="memory/episodes.jsonl",
    )

    session_id = agent_memory.start_session()
    print(f"\n[Session started: {session_id}]")
    print(f"[Memory status: {agent_memory.status()}]")
    print("\nType 'quit' to end the session.")
    print("Type 'status' to see memory state.")
    print("Type 'facts' to see all stored long-term facts.\n")

    while True:
        try:
            user_input = input("[You]: ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if not user_input:
            continue

        if user_input.lower() == "quit":
            break

        if user_input.lower() == "status":
            print(f"\n[Memory Status]: {agent_memory.status()}\n")
            continue

        if user_input.lower() == "facts":
            facts = agent_memory.long_term.all_facts()
            if facts:
                print("\n[Long-Term Facts]:")
                for k, v in facts.items():
                    print(f"  {k}: {v}")
            else:
                print("\n[No facts stored yet]")
            print()
            continue

        # Record user turn
        agent_memory.add_turn("user", user_input)

        # Run ReAct loop
        answer = react_loop_with_memory(user_input, agent_memory)

        # Record assistant turn
        agent_memory.add_turn("assistant", answer)

    # End session
    summary = input("\n[Session summary (press Enter to skip)]: ").strip()
    agent_memory.end_session(
        summary=summary or "Interactive session ended by user.",
        outcome="success",
    )
    print(f"\n[Final memory status]: {agent_memory.status()}")


if __name__ == "__main__":
    run_session()
