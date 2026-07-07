"""
Day 3 — Memory Systems for AI Agents
=====================================
Three layered memory types:
  1. ShortTermMemory  — sliding window of recent turns (in-context)
  2. LongTermMemory   — persistent key-value store (JSON on disk)
  3. EpisodicMemory   — timestamped session logs (JSONL diary)
"""

import json
import os
import time
from collections import deque
from datetime import datetime
from pathlib import Path
from typing import Any, Optional


# ---------------------------------------------------------------------------
# 1. SHORT-TERM MEMORY — Sliding window of recent conversation turns
# ---------------------------------------------------------------------------

class ShortTermMemory:
    """
    Holds the last `max_turns` conversation exchanges in memory.

    This is the simplest form of agent memory: keep recent context in the
    prompt window so the LLM can refer back to what was just said.

    Design choice: fixed-size deque automatically drops the oldest turn
    when capacity is exceeded, keeping token usage bounded.
    """

    def __init__(self, max_turns: int = 10):
        self.max_turns = max_turns
        self._history: deque[dict] = deque(maxlen=max_turns)

    def add(self, role: str, content: str) -> None:
        """Append a turn. role should be 'user' or 'assistant'."""
        self._history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
        })

    def get_history(self) -> list[dict]:
        """Return the full sliding window as a list of turn dicts."""
        return list(self._history)

    def get_context_string(self) -> str:
        """Format history as a plain-text block for injection into prompts."""
        if not self._history:
            return "(No conversation history yet.)"
        lines = []
        for turn in self._history:
            role = turn["role"].upper()
            lines.append(f"[{role}]: {turn['content']}")
        return "\n".join(lines)

    def clear(self) -> None:
        """Wipe the short-term memory (e.g. at the start of a new session)."""
        self._history.clear()

    def __len__(self) -> int:
        return len(self._history)

    def __repr__(self) -> str:
        return f"ShortTermMemory(turns={len(self._history)}, max={self.max_turns})"


# ---------------------------------------------------------------------------
# 2. LONG-TERM MEMORY — Persistent key-value store backed by JSON
# ---------------------------------------------------------------------------

class LongTermMemory:
    """
    Persistent factual memory that survives across sessions.

    The agent can explicitly store and retrieve named facts using
    `remember(key, value)` and `recall(key)`. All data is saved to a JSON
    file on disk so it's available the next time the agent starts.

    Use case: remembering user preferences, learned facts, past decisions.
    """

    def __init__(self, storage_path: str = "memory/long_term.json"):
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._store: dict[str, Any] = self._load()

    def _load(self) -> dict:
        """Load persisted memory from disk, or start fresh."""
        if self.storage_path.exists():
            with open(self.storage_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _save(self) -> None:
        """Persist current memory state to disk."""
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(self._store, f, indent=2, ensure_ascii=False)

    def remember(self, key: str, value: Any) -> None:
        """Store a fact. Overwrites any existing value for this key."""
        self._store[key] = {
            "value": value,
            "updated_at": datetime.utcnow().isoformat(),
        }
        self._save()
        print(f"[LongTermMemory] Stored: '{key}' = {value!r}")

    def recall(self, key: str) -> Optional[Any]:
        """Retrieve a stored fact by key. Returns None if not found."""
        entry = self._store.get(key)
        if entry:
            return entry["value"]
        return None

    def forget(self, key: str) -> bool:
        """Remove a fact from memory. Returns True if it existed."""
        if key in self._store:
            del self._store[key]
            self._save()
            return True
        return False

    def all_facts(self) -> dict:
        """Return all stored facts as a plain dict {key: value}."""
        return {k: v["value"] for k, v in self._store.items()}

    def search(self, query: str) -> dict:
        """Keyword search across all keys and string values."""
        query_lower = query.lower()
        results = {}
        for key, entry in self._store.items():
            value = str(entry["value"])
            if query_lower in key.lower() or query_lower in value.lower():
                results[key] = entry["value"]
        return results

    def __len__(self) -> int:
        return len(self._store)

    def __repr__(self) -> str:
        return f"LongTermMemory(facts={len(self._store)}, path='{self.storage_path}')"


# ---------------------------------------------------------------------------
# 3. EPISODIC MEMORY — Timestamped session logs (like a diary)
# ---------------------------------------------------------------------------

class EpisodicMemory:
    """
    Records complete agent sessions as discrete episodes.

    Each episode contains:
      - session_id: unique identifier
      - started_at / ended_at: timestamps
      - turns: full conversation turns
      - summary: what happened (agent-generated or manual)
      - outcome: success / partial / failure

    Episodes are appended to a JSONL file (one JSON object per line),
    making it easy to stream, parse, and search historical interactions.
    """

    def __init__(self, storage_path: str = "memory/episodes.jsonl"):
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._current_episode: Optional[dict] = None

    def start_episode(self, session_id: Optional[str] = None) -> str:
        """Begin a new episode. Returns the session_id."""
        sid = session_id or f"ep_{int(time.time())}"
        self._current_episode = {
            "session_id": sid,
            "started_at": datetime.utcnow().isoformat(),
            "ended_at": None,
            "turns": [],
            "summary": "",
            "outcome": "in_progress",
        }
        print(f"[EpisodicMemory] Started episode: {sid}")
        return sid

    def add_turn(self, role: str, content: str) -> None:
        """Record a turn within the current episode."""
        if self._current_episode is None:
            self.start_episode()
        self._current_episode["turns"].append({
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
        })

    def end_episode(self, summary: str = "", outcome: str = "success") -> None:
        """Close the current episode and append it to the JSONL log."""
        if self._current_episode is None:
            print("[EpisodicMemory] No active episode to end.")
            return
        self._current_episode["ended_at"] = datetime.utcnow().isoformat()
        self._current_episode["summary"] = summary
        self._current_episode["outcome"] = outcome

        with open(self.storage_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(self._current_episode, ensure_ascii=False) + "\n")

        print(f"[EpisodicMemory] Saved episode '{self._current_episode['session_id']}' — {outcome}")
        self._current_episode = None

    def load_all_episodes(self) -> list[dict]:
        """Read and return all past episodes from the JSONL log."""
        episodes = []
        if not self.storage_path.exists():
            return episodes
        with open(self.storage_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    episodes.append(json.loads(line))
        return episodes

    def search_episodes(self, query: str) -> list[dict]:
        """Keyword search across episode summaries and turn content."""
        query_lower = query.lower()
        results = []
        for episode in self.load_all_episodes():
            # Search in summary
            if query_lower in episode.get("summary", "").lower():
                results.append(episode)
                continue
            # Search in turn content
            for turn in episode.get("turns", []):
                if query_lower in turn.get("content", "").lower():
                    results.append(episode)
                    break
        return results

    def get_recent_episodes(self, n: int = 5) -> list[dict]:
        """Return the N most recent episodes."""
        return self.load_all_episodes()[-n:]

    @property
    def current_episode(self) -> Optional[dict]:
        return self._current_episode

    def __repr__(self) -> str:
        total = len(self.load_all_episodes())
        active = "yes" if self._current_episode else "no"
        return f"EpisodicMemory(total_episodes={total}, active={active})"


# ---------------------------------------------------------------------------
# UNIFIED MEMORY MANAGER — wires all three layers together
# ---------------------------------------------------------------------------

class AgentMemory:
    """
    Unified interface to all three memory systems.

    Provides a single object that the agent interacts with,
    abstracting away which layer is responsible for each operation.
    """

    def __init__(
        self,
        short_term_window: int = 10,
        long_term_path: str = "memory/long_term.json",
        episodic_path: str = "memory/episodes.jsonl",
    ):
        self.short_term = ShortTermMemory(max_turns=short_term_window)
        self.long_term = LongTermMemory(storage_path=long_term_path)
        self.episodic = EpisodicMemory(storage_path=episodic_path)

    def add_turn(self, role: str, content: str) -> None:
        """Record a turn in both short-term and current episode."""
        self.short_term.add(role, content)
        self.episodic.add_turn(role, content)

    def remember_fact(self, key: str, value: Any) -> None:
        """Persist an important fact to long-term memory."""
        self.long_term.remember(key, value)

    def recall_fact(self, key: str) -> Optional[Any]:
        """Retrieve a fact from long-term memory."""
        return self.long_term.recall(key)

    def start_session(self) -> str:
        """Begin a new episodic session."""
        self.short_term.clear()
        return self.episodic.start_episode()

    def end_session(self, summary: str = "", outcome: str = "success") -> None:
        """End the current episodic session."""
        self.episodic.end_episode(summary=summary, outcome=outcome)

    def get_prompt_context(self) -> str:
        """
        Build a rich context block to inject into the agent's system prompt.
        Includes: long-term facts + recent conversation history.
        """
        facts = self.long_term.all_facts()
        facts_str = "\n".join(f"  - {k}: {v}" for k, v in facts.items()) or "  (none yet)"
        history_str = self.short_term.get_context_string()

        return f"""=== AGENT MEMORY ===

[Long-Term Facts]
{facts_str}

[Recent Conversation]
{history_str}

==================="""

    def status(self) -> dict:
        """Return a summary of all memory layer states."""
        return {
            "short_term_turns": len(self.short_term),
            "long_term_facts": len(self.long_term),
            "total_episodes": len(self.episodic.load_all_episodes()),
            "active_episode": self.episodic.current_episode is not None,
        }

    def __repr__(self) -> str:
        s = self.status()
        return (
            f"AgentMemory("
            f"short_term={s['short_term_turns']} turns, "
            f"long_term={s['long_term_facts']} facts, "
            f"episodes={s['total_episodes']})"
        )
