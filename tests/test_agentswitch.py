"""Unit tests for AgentSwitch."""

import json
import tempfile
import unittest
from pathlib import Path

from agentswitch.core import build_handoff, discover_sessions, search_sessions


class TestAgentSwitch(unittest.TestCase):
    def test_discover_search_and_handoff(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "claude"
            root.mkdir()
            sfile = root / "session-abc.jsonl"
            sfile.write_text(
                json.dumps({"role": "user", "content": "Build STM32 CAN driver"}) + "\n"
                + json.dumps({"role": "assistant", "content": "Created can_bus.c and tested timing."}) + "\n",
                encoding="utf-8",
            )
            found = discover_sessions(roots=[("claude", root)])
            self.assertEqual(len(found), 1)
            self.assertEqual(found[0].session_id, "session-abc")

            hits = search_sessions(found, "stm32 can")
            self.assertEqual(len(hits), 1)
            self.assertEqual(len(search_sessions(found, "kubernetes")), 0)

            brief = build_handoff(found[0])
            self.assertIn("AgentSwitch Handoff Brief", brief)
            self.assertIn("STM32 CAN driver", brief)
            self.assertIn("can_bus.c", brief)


if __name__ == "__main__":
    unittest.main()
