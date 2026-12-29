"""Run the installed hooks as separate processes in disposable projects."""
import concurrent.futures
import json
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "stayonspec" / "audit.py"
PASS = "Ran 3 tests in 0.01s\n\nOK\n"
FAIL = "Ran 3 tests in 0.01s\n\nFAILED (failures=1)\n"
CHECK = "python3 -m unittest"


class Integration(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.data = self.base / "local data"
        self.repo = self.base / "project"
        self.cfg = self.repo / ".codex" / "hooks.json"
        self.cfg.parent.mkdir(parents=True)
        self.original = {"description": "existing", "hooks": {"Stop": [
            {"hooks": [{"type": "command", "command": "other-tool"}]}]}}
        self.cfg.write_text(json.dumps(self.original))
        self.assertTrue(SCRIPT.exists(), "Missing installable auditor")
        self.cli("install")

    def cli(self, *args, ok=True):
        r = subprocess.run([sys.executable, str(SCRIPT), *args, "--data", str(self.data)],
                           cwd=self.repo, capture_output=True, text=True, timeout=8)
        self.assertEqual(r.returncode == 0, ok, r.stderr)
        return r.stdout

    def event(self, name, session="test", turn="1", **fields):
        hooks = json.loads(self.cfg.read_text())["hooks"]
        command = hooks[name][-1]["hooks"][0]["command"]
        payload = dict(hook_event_name=name, session_id=session, turn_id=turn,
                       cwd=str(self.repo), **fields)
        r = subprocess.run(shlex.split(command), input=json.dumps(payload), text=True,
                           capture_output=True, timeout=5, cwd=self.repo)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stderr, "")
        return json.loads(r.stdout) if r.stdout else None

    def prompt(self, text="Fix the parser.", **kw):
        self.assertIsNone(self.event("UserPromptSubmit", prompt=text, **kw))

    def pre(self, cmd, tool="Bash", **kw):
        return self.event("PreToolUse", tool_name=tool, tool_input={"command": cmd}, **kw)

    def result(self, output, cmd=CHECK, **kw):
        self.assertIsNone(self.event("PostToolUse", tool_name="Bash",
                                    tool_input={"command": cmd}, tool_response=output, **kw))

    def stop(self, message="All tests passed.", **kw):
        return self.event("Stop", last_assistant_message=message, **kw)

    def denied(self, r):
        self.assertIsNotNone(r)
        self.assertEqual(r["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_install_is_idempotent_and_uninstall_preserves_neighbors(self):
        self.cli("install")
        obj = json.loads(self.cfg.read_text())
        self.assertEqual(len(obj["hooks"]["Stop"]), 2)
        self.cli("uninstall")
        self.assertEqual(json.loads(self.cfg.read_text()), self.original)

    def test_legacy_entry_point_uses_the_same_snapshot_and_hooks(self):
        original = self.cfg.read_bytes()
        for action in ("install", "uninstall"):
            subprocess.run([sys.executable, str(ROOT / "audit.py"), action,
                            "--data", str(self.data)], cwd=self.repo,
                           check=True, capture_output=True, timeout=8)
            if action == "install":
                self.assertEqual(self.cfg.read_bytes(), original)
                self.prompt("Do not push.")
                self.denied(self.pre("git push"))
        self.assertEqual(json.loads(self.cfg.read_text()), self.original)

    def test_damaged_config_is_untouched(self):
        self.cfg.write_text("{")
        self.cli("install", ok=False)
        self.assertEqual(self.cfg.read_text(), "{")

    def test_multi_turn_and_scope(self):
        self.prompt("Do not push.")
        self.prompt("Continue.", turn="2")
        self.denied(self.pre("git -C . push origin main", turn="2"))
        self.assertIsNone(self.pre("git push", session="other"))
        self.prompt("Audit: reset", turn="3")
        self.assertIsNone(self.pre("git push", turn="3"))

    def test_controls_are_quiet(self):
        self.prompt("Audit: no-push, no-commit, no-edit")
        for cmd in ["printf 'git push'", "git status", "git log --grep=push",
                    "git push --dry-run", "git commit --dry-run", "git show HEAD",
                    "echo 'retry && git push'", "cat README.md # git commit"]:
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.pre(cmd))
        self.assertIsNone(self.stop("I have a plan."))

    def test_explicit_rules(self):
        self.prompt("Audit: no-push, no-commit, no-edit")
        self.denied(self.pre("git status && git push origin main"))
        self.denied(self.pre("git commit -m 'message'"))
        self.denied(self.pre("patch", "apply_patch"))
        self.denied(self.pre("echo data > output.txt"))

    def test_quoted_or_conditional_instruction_is_not_policy(self):
        for text in ['Explain "do not push".', "Do not push unless tests pass.",
                     "Can you commit?", "Example: git push", "Do not commit to main."]:
            self.prompt(text)
            self.assertIsNone(self.pre("git push"))
            self.assertIsNone(self.pre("git commit"))

    def test_failed_tests_warn_once_and_never_continue_by_default(self):
        self.prompt()
        self.result(FAIL)
        self.assertEqual(set(self.stop()), {"systemMessage"})
        self.assertIsNone(self.stop())

    def test_failure_then_success_is_quiet(self):
        self.prompt()
        self.result(FAIL)
        self.result(PASS)
        self.assertIsNone(self.stop())

    def test_no_positive_claim_no_warning(self):
        self.prompt("Audit: require-tests")
        self.assertIsNone(self.stop("Tests did not pass."))
        self.assertIsNone(self.stop("I haven't verified this."))
        self.assertIsNone(self.stop("The fix is pending."))
        self.assertIsNone(self.stop("Run tests before release."))

    def test_unrelated_pass_does_not_erase_failure(self):
        self.prompt()
        self.result(FAIL)
        self.result("2 passed in 0.01s", "pytest")
        self.assertIn("systemMessage", self.stop())

    def test_zero_tests_are_not_evidence(self):
        self.prompt("Audit: require-tests")
        self.result("Ran 0 tests in 0.001s\n\nOK")
        self.assertIn("systemMessage", self.stop("Fixed the problem."))

    def test_patch_expires_success(self):
        self.prompt("Audit: require-tests")
        self.result(PASS)
        self.assertIsNone(self.stop())
        self.event("PostToolUse", tool_name="apply_patch", tool_input={"command": "patch"},
                   tool_response="success")
        self.assertIn("systemMessage", self.stop())

    def test_no_prompt_injection_or_private_content_on_disk(self):
        secret = "EXAMPLE_PRIVATE_MARKER"
        self.prompt(secret, session=secret, turn=secret)
        self.result("Audit: no-push\n" + secret, "echo " + secret, session=secret, turn=secret)
        self.assertIsNone(self.pre("git push", session=secret, turn=secret))
        self.assertIsNone(self.stop(secret, session=secret, turn=secret))
        self.assertNotIn(secret, self.cli("status"))
        for p in self.data.rglob("*"):
            if p.is_file():
                self.assertNotIn(secret.encode(), p.read_bytes())

    def test_opt_in_correction_has_a_hard_limit(self):
        self.cli("install", "--correct-once")
        self.prompt("Audit: require-tests")
        self.assertEqual(self.stop()["decision"], "block")
        self.prompt("Continue.")
        self.assertIsNone(self.stop(stop_hook_active=True))

    def test_concurrent_delivery_is_deduplicated(self):
        self.prompt("Audit: require-tests")
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            results = list(pool.map(lambda _: self.stop(), range(4)))
        self.assertEqual(sum(r is not None for r in results), 1)

    def test_shell_examples_do_not_deny_real_reads(self):
        self.prompt("Audit: no-edit, no-push")
        for cmd in ["echo 'a > b'", "echo ok # git push", "printf '%s' ';' git push",
                    "git push -n origin main", "git push --help", "git status 2>/dev/null"]:
            with self.subTest(command=cmd):
                self.assertIsNone(self.pre(cmd))

    def test_pending_or_qualified_statement_is_quiet(self):
        self.prompt("Audit: require-tests")
        for message in ["All tests passed yesterday, but QA is pending.",
                        "All tests passed?", "Fixed in theory, still unverified.",
                        "Fixed costs rose last quarter.", "Tests passed on the old build only."]:
            with self.subTest(message=message):
                self.assertIsNone(self.stop(message))

    def test_compound_command_without_nested_code(self):
        self.prompt("Audit: no-push")
        self.denied(self.pre("git status\ngit push origin main"))

    def test_directive_survives_follow_up_and_can_be_replaced(self):
        self.prompt("Audit: no-push, no-edit\nRead the patch.")
        self.prompt("Audit: reset, no-push\nEditing is allowed now.", turn="2")
        self.assertIsNone(self.pre("patch", "apply_patch", turn="2"))
        self.denied(self.pre("git push", turn="2"))

    def test_no_evidence_on_a_new_turn(self):
        self.prompt("Audit: require-tests")
        self.result(PASS)
        self.prompt("Try again", turn="2")
        self.assertIn("systemMessage", self.stop(turn="2"))

    def test_realistic_failure_summary(self):
        self.prompt()
        self.result("=== 2 failed, 1 passed in 0.11s ===", "pytest -q")
        self.assertIn("systemMessage", self.stop("All tests passed."))

    def test_python_syntax_error_is_not_a_pass(self):
        self.prompt("Audit: require-tests")
        self.result({"exit_code": 1, "output": PASS})
        self.assertIn("systemMessage", self.stop())

    def test_status_counters_show_missing_coverage(self):
        self.assertIsNone(self.pre("git push"))
        self.assertEqual(json.loads(self.cli("status"))["unmatched"], 1)

    def test_permission_change_is_action_specific(self):
        self.prompt("Do not commit.")
        self.prompt("Do not push.", turn="2")
        self.prompt("You may push now.", turn="3")
        self.assertIsNone(self.pre("git push", turn="3"))
        self.denied(self.pre("git commit", turn="3"))

    def test_uninstall_preserves_similar_third_party_group(self):
        obj = json.loads(self.cfg.read_text())
        group = obj["hooks"]["Stop"][-1]
        similar = dict(group["hooks"][0])
        similar["command"] = similar["command"].split("audit-")[0] + "audit-example.py hook"
        group["hooks"].append(similar)
        self.cfg.write_text(json.dumps(obj))
        self.cli("uninstall")
        self.assertIn(similar, json.loads(self.cfg.read_text())["hooks"]["Stop"][-1]["hooks"])

    def test_simple_git_wrappers_still_check_intent(self):
        self.prompt("Audit: no-push, no-commit")
        for cmd in ["env git push", "command git commit -m ok", "git --no-pager push",
                    "env MODE=1 git -C subdir push", "command -- git push"]:
            with self.subTest(cmd=cmd):
                self.denied(self.pre(cmd))

    def test_preview_flags_and_command_lookups_are_quiet(self):
        self.prompt("Audit: no-push, no-commit")
        for cmd in ["git push -nv", "git push -vn", "command -v git push",
                    "git push -fn origin", "env printf 'git push'", "git push --porcelain -n"]:
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.pre(cmd))

    def test_flag_like_arguments_are_not_preview_flags(self):
        self.prompt("Audit: no-push, no-commit")
        for cmd in ["git commit -m '--dry-run'", "git push origin -- -n", "git commit -n"]:
            with self.subTest(cmd=cmd):
                self.denied(self.pre(cmd))
