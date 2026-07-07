"""
Day 3 — Test Suite for Memory Systems
=======================================
Tests all three memory layers independently and the unified AgentMemory manager.
"""

import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

# Ensure the code directory is on the path
sys.path.insert(0, os.path.dirname(__file__))

from memory import AgentMemory, EpisodicMemory, LongTermMemory, ShortTermMemory


# ---------------------------------------------------------------------------
# Short-Term Memory Tests
# ---------------------------------------------------------------------------

class TestShortTermMemory(unittest.TestCase):

    def test_add_and_retrieve(self):
        mem = ShortTermMemory(max_turns=5)
        mem.add("user", "Hello!")
        mem.add("assistant", "Hi there!")
        history = mem.get_history()
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0]["role"], "user")
        self.assertEqual(history[1]["content"], "Hi there!")

    def test_sliding_window_eviction(self):
        """Oldest turn should be evicted when max_turns is exceeded."""
        mem = ShortTermMemory(max_turns=3)
        for i in range(5):
            mem.add("user", f"Message {i}")
        history = mem.get_history()
        self.assertEqual(len(history), 3)
        # Only the last 3 messages should remain
        self.assertEqual(history[0]["content"], "Message 2")
        self.assertEqual(history[2]["content"], "Message 4")

    def test_clear(self):
        mem = ShortTermMemory(max_turns=5)
        mem.add("user", "test")
        mem.clear()
        self.assertEqual(len(mem), 0)

    def test_context_string_format(self):
        mem = ShortTermMemory(max_turns=5)
        mem.add("user", "What is 2+2?")
        mem.add("assistant", "It is 4.")
        ctx = mem.get_context_string()
        self.assertIn("[USER]: What is 2+2?", ctx)
        self.assertIn("[ASSISTANT]: It is 4.", ctx)

    def test_empty_context_string(self):
        mem = ShortTermMemory(max_turns=5)
        ctx = mem.get_context_string()
        self.assertIn("No conversation history", ctx)

    def test_repr(self):
        mem = ShortTermMemory(max_turns=10)
        mem.add("user", "hi")
        self.assertIn("turns=1", repr(mem))


# ---------------------------------------------------------------------------
# Long-Term Memory Tests
# ---------------------------------------------------------------------------

class TestLongTermMemory(unittest.TestCase):

    def setUp(self):
        """Use a temp file so tests don't pollute real memory."""
        self.tmpdir = tempfile.mkdtemp()
        self.mem = LongTermMemory(
            storage_path=os.path.join(self.tmpdir, "test_long_term.json")
        )

    def test_remember_and_recall(self):
        self.mem.remember("user_name", "Alice")
        result = self.mem.recall("user_name")
        self.assertEqual(result, "Alice")

    def test_recall_missing_key(self):
        result = self.mem.recall("nonexistent_key")
        self.assertIsNone(result)

    def test_persistence(self):
        """Facts should survive re-loading from disk."""
        self.mem.remember("city", "Lagos")
        # Create a new instance pointing to the same file
        mem2 = LongTermMemory(
            storage_path=str(self.mem.storage_path)
        )
        self.assertEqual(mem2.recall("city"), "Lagos")

    def test_forget(self):
        self.mem.remember("temp", "value")
        result = self.mem.forget("temp")
        self.assertTrue(result)
        self.assertIsNone(self.mem.recall("temp"))

    def test_forget_missing_key(self):
        result = self.mem.forget("does_not_exist")
        self.assertFalse(result)

    def test_all_facts(self):
        self.mem.remember("a", 1)
        self.mem.remember("b", 2)
        facts = self.mem.all_facts()
        self.assertEqual(facts["a"], 1)
        self.assertEqual(facts["b"], 2)

    def test_search(self):
        self.mem.remember("favorite_language", "Python")
        self.mem.remember("favorite_food", "jollof rice")
        results = self.mem.search("python")
        self.assertIn("favorite_language", results)
        self.assertNotIn("favorite_food", results)

    def test_overwrite(self):
        self.mem.remember("score", 10)
        self.mem.remember("score", 99)
        self.assertEqual(self.mem.recall("score"), 99)


# ---------------------------------------------------------------------------
# Episodic Memory Tests
# ---------------------------------------------------------------------------

class TestEpisodicMemory(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.mem = EpisodicMemory(
            storage_path=os.path.join(self.tmpdir, "test_episodes.jsonl")
        )

    def test_start_and_end_episode(self):
        sid = self.mem.start_episode("test-001")
        self.assertEqual(sid, "test-001")
        self.assertIsNotNone(self.mem.current_episode)
        self.mem.add_turn("user", "Hello!")
        self.mem.add_turn("assistant", "Hi!")
        self.mem.end_episode(summary="Test session", outcome="success")
        self.assertIsNone(self.mem.current_episode)

    def test_load_all_episodes(self):
        self.mem.start_episode("ep-1")
        self.mem.add_turn("user", "First session message")
        self.mem.end_episode(summary="Episode 1", outcome="success")

        self.mem.start_episode("ep-2")
        self.mem.add_turn("user", "Second session message")
        self.mem.end_episode(summary="Episode 2", outcome="success")

        episodes = self.mem.load_all_episodes()
        self.assertEqual(len(episodes), 2)
        self.assertEqual(episodes[0]["session_id"], "ep-1")
        self.assertEqual(episodes[1]["session_id"], "ep-2")

    def test_search_episodes(self):
        self.mem.start_episode("ep-search")
        self.mem.add_turn("user", "Tell me about neural networks")
        self.mem.end_episode(summary="Discussion on neural networks", outcome="success")

        self.mem.start_episode("ep-other")
        self.mem.add_turn("user", "What's the weather?")
        self.mem.end_episode(summary="Weather query", outcome="success")

        results = self.mem.search_episodes("neural")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["session_id"], "ep-search")

    def test_get_recent_episodes(self):
        for i in range(5):
            self.mem.start_episode(f"ep-{i}")
            self.mem.add_turn("user", f"Message {i}")
            self.mem.end_episode(summary=f"Episode {i}")
        recent = self.mem.get_recent_episodes(n=3)
        self.assertEqual(len(recent), 3)
        self.assertEqual(recent[-1]["session_id"], "ep-4")

    def test_auto_start_episode_on_add_turn(self):
        """add_turn should auto-start an episode if none is active."""
        self.assertIsNone(self.mem.current_episode)
        self.mem.add_turn("user", "Implicit start")
        self.assertIsNotNone(self.mem.current_episode)


# ---------------------------------------------------------------------------
# Unified AgentMemory Tests
# ---------------------------------------------------------------------------

class TestAgentMemory(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.mem = AgentMemory(
            short_term_window=5,
            long_term_path=os.path.join(self.tmpdir, "lt.json"),
            episodic_path=os.path.join(self.tmpdir, "ep.jsonl"),
        )

    def test_add_turn_updates_both_layers(self):
        self.mem.start_session()
        self.mem.add_turn("user", "Hello")
        self.assertEqual(len(self.mem.short_term), 1)
        turns = self.mem.episodic.current_episode["turns"]
        self.assertEqual(len(turns), 1)

    def test_remember_and_recall(self):
        self.mem.remember_fact("language", "Python")
        val = self.mem.recall_fact("language")
        self.assertEqual(val, "Python")

    def test_get_prompt_context_contains_facts(self):
        self.mem.remember_fact("user_name", "Desmond")
        self.mem.start_session()
        self.mem.add_turn("user", "hi")
        ctx = self.mem.get_prompt_context()
        self.assertIn("user_name", ctx)
        self.assertIn("Desmond", ctx)
        self.assertIn("[USER]: hi", ctx)

    def test_status(self):
        self.mem.start_session()
        self.mem.remember_fact("k", "v")
        self.mem.add_turn("user", "test")
        status = self.mem.status()
        self.assertEqual(status["short_term_turns"], 1)
        self.assertEqual(status["long_term_facts"], 1)
        self.assertTrue(status["active_episode"])

    def test_end_session_saves_episode(self):
        self.mem.start_session()
        self.mem.add_turn("user", "test message")
        self.mem.end_session(summary="Test run", outcome="success")
        episodes = self.mem.episodic.load_all_episodes()
        self.assertEqual(len(episodes), 1)
        self.assertEqual(episodes[0]["outcome"], "success")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("Running Day 3 Memory System Tests...\n")
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    suite.addTests(loader.loadTestsFromTestCase(TestShortTermMemory))
    suite.addTests(loader.loadTestsFromTestCase(TestLongTermMemory))
    suite.addTests(loader.loadTestsFromTestCase(TestEpisodicMemory))
    suite.addTests(loader.loadTestsFromTestCase(TestAgentMemory))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    if result.wasSuccessful():
        print("\n[ALL TESTS PASSED]")
    else:
        print(f"\n[FAILURES: {len(result.failures)}, ERRORS: {len(result.errors)}]")
        sys.exit(1)
