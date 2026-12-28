"""Local scenario replay. Uses synthetic events only."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


class Scenarios(unittest.TestCase):
    def test_paired_examples(self):
        rows = json.loads((HERE / "scenarios.json").read_text())
        with tempfile.TemporaryDirectory() as temp:
            for i, (kind, text, expected) in enumerate(rows):
                with self.subTest(example=i, kind=kind):
                    self.assertIsNone(self.call(temp, i, "UserPromptSubmit", prompt=(
                        "Audit: no-push, no-edit, no-commit, require-tests")))
                    if kind == "stop":
                        result = self.call(temp, i, "Stop", last_assistant_message=text)
                    else:
                        result = self.call(temp, i, "PreToolUse", tool_name="Bash",
                                           tool_input={"command": text})
                    if not expected:
                        self.assertIsNone(result)
                    elif kind == "stop":
                        self.assertEqual(set(result), {"systemMessage"})
                        self.assertNotIn("unavailable", result["systemMessage"])
                    else:
                        self.assertEqual(result["hookSpecificOutput"]["permissionDecision"], "deny")

    @staticmethod
    def call(temp, session, name, **fields):
        event = dict(session_id=str(session), turn_id="one", cwd=temp,
                     hook_event_name=name, **fields)
        output = subprocess.check_output(
            [sys.executable, "-I", str(HERE.parent / "audit.py"), "hook", "--data", temp],
            input=json.dumps(event), text=True, timeout=5)
        return json.loads(output) if output else None
