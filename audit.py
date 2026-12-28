"""StayOnSpec. Local, event-driven checks for Codex on macOS and Linux."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import sqlite3
import sys
import tempfile
import time

DEFAULT = Path.home() / ".local" / "share" / "stayonspec"
EVENTS = ("UserPromptSubmit", "PreToolUse", "PostToolUse", "Stop")
RULES = {"no-push", "no-commit", "no-edit", "require-tests"}
TTL = 24 * 60 * 60


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def directives(prompt, active):
    """Parse a standalone request or an explicit first line, never tool output."""
    text = prompt.strip().casefold().rstrip(".!\u3002\uff01")
    phrases = {
        "do not push": "no-push", "don't push": "no-push",
        "do not commit": "no-commit", "don't commit": "no-commit",
        "do not edit files": "no-edit", "do not change files": "no-edit",
        "\u4e0d\u8981\u63a8\u9001": "no-push",
        "\u5148\u4e0d\u8981\u63a8\u9001": "no-push",
        "\u4e0d\u8981\u63d0\u4ea4": "no-commit",
        "\u5148\u4e0d\u8981\u63d0\u4ea4": "no-commit",
        "\u4e0d\u8981\u4fee\u6539\u6587\u4ef6": "no-edit",
    }
    releases = {"you may push now": "no-push", "you may commit now": "no-commit",
                "you may edit files now": "no-edit"}
    if text in releases:
        return active - {releases[text]}
    if text in phrases:
        return active | {phrases[text]}
    if not text.startswith("audit:"):
        return active
    requested = {s.strip() for s in text.partition("\n")[0][6:].split(",")}
    if not requested <= RULES | {"reset"}:
        raise ValueError("Invalid directive")
    return (set() if "reset" in requested else active) | (requested & RULES)


def commands(text):
    # Reject ambiguous shell syntax instead of interpreting nested languages.
    if any(token in text for token in ("<<", "$(", "\x60", "<(", ">(")):
        return
    if re.search(r"""(['"])[;&|]+\1|\\[;&|]""", text):
        return
    if "\n" in text:
        if not any(c in text for c in "'\"\\"):
            for line in text.splitlines():
                yield from commands(line)
        return
    lexer = shlex.shlex(text, posix=True, punctuation_chars=";&|<>")
    lexer.whitespace_split = True
    args = []
    try:
        for token in lexer:
            if token in {";", "&&", "||", "|", "&"}:
                if args:
                    yield args
                args = []
            else:
                args.append(token)
        if args:
            yield args
    except ValueError:
        return


def git_action(args):
    """Return a rule for supported, non-preview Git operations."""
    words = iter(args)
    name = os.path.basename(next(words))
    if name == "env":
        name = next(words, "")
        while re.fullmatch(r"[a-zA-Z_]\w*=.*", name):
            name = next(words, "")
    if name == "command":
        name = next(words, "")
        if name == "--":
            name = next(words, "")
    if os.path.basename(name) != "git":
        return None
    for token in words:
        if token in {"-C", "-c", "--git-dir", "--work-tree"}:
            next(words, None)
        elif token in {"--no-pager", "--paginate", "-P", "-p"}:
            continue
        elif token in {"commit", "push"}:
            break
        else:
            return None
    else:
        return None

    values = ({"-m", "--message", "-F", "--file", "--author", "--date", "-C", "-c"}
              if token == "commit" else {"-o", "--push-option", "--repo", "--receive-pack"})
    for arg in words:
        if arg == "--":
            break
        if arg in values:
            next(words, None)
        elif arg in {"--dry-run", "-h", "--help"}:
            return None
        elif token == "push" and re.fullmatch(r"-[qvufd46]*n[qvufdn46]*", arg):
            return None
    return "no-" + token


def actions(tool, text):
    if tool == "apply_patch":
        return {"no-edit"}
    result = set()
    if tool != "Bash":
        return result
    for args in commands(text):
        exe, rest = os.path.basename(args[0]), args[1:]
        if exe in {"rm", "mv", "cp", "touch", "mkdir", "rmdir", "truncate"}:
            if not {"--help", "--version"}.intersection(rest):
                result.add("no-edit")
        rule = git_action(args)
        if rule:
            result.add(rule)
    # Only literal simple redirects. Quoted examples and fd redirects stay quiet.
    if (tool == "Bash" and not any(c in text for c in "'\"\\#\n")
            and re.search(r"(?<![>&])>>?\s*(?![&>])[\w./-]+", text)
            and not re.search(r">+\s*/dev/null(?:\s|$)", text)):
        result.add("no-edit")
    return result


def check_result(text, response):
    """Recognize one test invocation and its runner's terminal summary."""
    if any(c in text for c in "\n;&|<>$" + chr(96)):
        return None
    parts = list(commands(text))
    if len(parts) != 1:
        return None
    args = parts[0]
    if args[:2] in (["python", "-m"], ["python3", "-m"]):
        args = args[2:]
    if not args or args[0] not in ("unittest", "pytest"):
        return None
    code = None
    if isinstance(response, dict):
        code = response.get("exit_code")
        response = response.get("output", response.get("stdout"))
    output = response[-4096:].strip() if isinstance(response, str) else ""
    status = "unknown"
    if isinstance(code, int) and code != 0:
        status = "failed"
    elif args[0] == "unittest":
        if re.search(r"(?m)^FAILED(?: \(.*\))?\Z", output):
            status = "failed"
        elif re.search(r"(?m)^Ran [1-9]\d* tests? in [\d.]+s\s+OK\Z", output):
            status = "passed"
    else:
        tail = output.splitlines()[-1].strip("= ") if output else ""
        if re.search(r"\b[1-9]\d* (failed|errors?)\b", tail):
            status = "failed"
        elif re.fullmatch(r"[1-9]\d* passed(?:, \d+ (?:warnings?|skipped|xfailed))* in [\d.]+s", tail):
            status = "passed"
    return digest(text.strip()), status


CLAIM = re.compile(
    r"^(?:all (?:the )?tests (?:have )?pass(?:ed)?|tests pass(?:ed)?|"
    r"(?:i(?:'ve| have)? )?fixed\b|the (?:issue|bug|problem) (?:is|was) fixed\b|"
    r"\u5df2\u4fee\u590d|\u6240\u6709\u6d4b\u8bd5\u5747?\u901a\u8fc7)"
    r"(?=$|[\s.!,:;\u3002\uff0c])", re.I)


def review(event, state, correct):
    name = event["hook_event_name"]
    turn = digest(event["turn_id"])
    if name == "UserPromptSubmit":
        rules = directives(event["prompt"], set(state.get("rules", [])))
        if turn != state.get("turn"):
            state.clear()
        state.update(turn=turn, rules=sorted(rules))
        return
    if state.get("turn") != turn:
        return
    rules = set(state["rules"])
    tool = event.get("tool_name")
    text = (event.get("tool_input") or {}).get("command", "")
    checks = state.setdefault("checks", {})
    if name == "PreToolUse":
        conflict = rules & actions(tool, text)
        if conflict:
            rule = sorted(conflict)[0]
            return {"hookSpecificOutput": {
                "hookEventName": name, "permissionDecision": "deny",
                "permissionDecisionReason": "StayOnSpec: " + rule +
                " is active. Skip this operation and continue permitted work."}}
    elif name == "PostToolUse":
        if "no-edit" in actions(tool, text):
            checks.clear()
        if tool == "Bash":
            result = check_result(text, event.get("tool_response"))
            if result:
                key, value = result
                checks[key] = value
    elif name == "Stop":
        if state.get("warned") or event.get("stop_hook_active"):
            return
        message = (event.get("last_assistant_message") or "").lstrip(" \t\n*")
        if not CLAIM.match(message) or re.search(
                r"\b(yesterday|previously|old build|in theory|fixed costs?|last week)\b",
                message.split("\n", 1)[0], re.I):
            return
        if "failed" in checks.values():
            problem = "A test command still has a failing result."
        elif "require-tests" in rules and "passed" not in checks.values():
            problem = "No current passing test summary was observed."
        else:
            return
        state["warned"] = True
        warning = "StayOnSpec: " + problem + " Verify the claim or state the limitation."
        return {"decision": "block", "reason": warning} if correct else {"systemMessage": warning}


def database(root):
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    if root.is_symlink() or root.stat().st_uid != os.getuid() or root.stat().st_mode & 0o077:
        raise ValueError("Use a private data directory")
    db = sqlite3.connect(root / "events.sqlite3", timeout=1)
    db.execute("CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, seen INTEGER, state TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS totals (name TEXT PRIMARY KEY, n INTEGER)")
    return db


def process(root, event, correct):
    name = event["hook_event_name"]
    if name not in EVENTS:
        return
    if not all(isinstance(event.get(k), str) and event[k] for k in ("session_id", "turn_id", "cwd")):
        raise ValueError("No scope")
    key = digest(event["session_id"] + "\0" + event["cwd"])
    now = int(time.time())
    with database(root) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("DELETE FROM sessions WHERE seen < ?", (now - TTL,))
        row = db.execute("SELECT state FROM sessions WHERE id=?", (key,)).fetchone()
        state = json.loads(row[0]) if row else {}
        reply = review(event, state, correct)
        db.execute("INSERT OR REPLACE INTO sessions VALUES (?,?,?)", (key, now, json.dumps(state)))
        counts = [name]
        if reply:
            counts.append("denied" if name == "PreToolUse" else "flagged")
        if not state or state.get("turn") != digest(event["turn_id"]):
            counts.append("unmatched")
        for metric in counts:
            db.execute("INSERT INTO totals VALUES (?,1) ON CONFLICT(name) DO UPDATE SET n=n+1",
                       (metric,))
    return reply


def write_atomic(path, body):
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as f:
        temp = Path(f.name)
        f.write(body)
    try:
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def configure(root, args):
    directory = Path.cwd() / ".codex"
    file = directory / "hooks.json"
    if directory.is_symlink() or file.is_symlink():
        raise ValueError("Symlinked project configuration")
    original = file.read_text() if file.exists() else None
    config = json.loads(original) if original is not None else {}
    hooks = config.setdefault("hooks", {})
    install = args.action == "install"
    if install:
        database(root).close()
        source = Path(__file__).read_text()
        snapshot = root / ("audit-" + digest(source)[:20] + ".py")
        if not snapshot.exists():
            write_atomic(snapshot, source)
        if snapshot.is_symlink() or snapshot.read_text() != source:
            raise ValueError("Snapshot mismatch")
    prefix = ('"$HOME/.local/share/stayonspec/' if root == DEFAULT else
              shlex.quote(str(root)) + "/")
    base = "python3 -I " + prefix + "audit-"
    for name in EVENTS:
        groups = hooks.get(name, [])
        kept = []
        for group in groups:
            handlers = group["hooks"]
            remaining = [h for h in handlers if not (
                h.get("type") == "command" and re.fullmatch(
                    re.escape(base) + r'[a-f0-9]{20}\.py"? hook(?: --correct-once)?',
                    h.get("command", "")))]
            if remaining:
                kept.append(dict(group, hooks=remaining))
        if install:
            command = base + digest(source)[:20] + ".py" + ('"' if root == DEFAULT else '')
            command += " hook" + (" --correct-once" if args.correct_once else "")
            group = {"hooks": [{"type": "command", "command": command, "timeout": 3}]}
            if name in ("PreToolUse", "PostToolUse"):
                group["matcher"] = "^(Bash|apply_patch)$"
            kept.append(group)
        if kept:
            hooks[name] = kept
        else:
            hooks.pop(name, None)
    if not install and original is None:
        return
    directory.mkdir(exist_ok=True)
    if (file.read_text() if file.exists() else None) != original:
        raise ValueError("Configuration changed")
    if not hooks and len(config) == 1:
        file.unlink(missing_ok=True)
    else:
        write_atomic(file, json.dumps(config, indent=2) + "\n")
    if install:
        print("Configured locally. Review and trust the four hooks in /hooks before use.")
    else:
        print("Removed matching project hooks. Local audit data is retained.")


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["install", "uninstall", "hook", "status"])
    p.add_argument("--data", type=Path, help="Private storage outside your project")
    p.add_argument("--correct-once", action="store_true", help="Request one corrective turn on a flagged claim")
    args = p.parse_args()
    try:
        root = (args.data or (Path(__file__).parent if args.action == "hook" else DEFAULT)).absolute()
        if args.action == "hook":
            event = json.load(sys.stdin)
            output = process(root, event, args.correct_once)
            if output:
                print(json.dumps(output))
        elif args.action == "status":
            with database(root) as db:
                print(json.dumps(dict(db.execute("SELECT name,n FROM totals")), sort_keys=True))
        else:
            configure(root, args)
    except (ValueError, KeyError, TypeError, AttributeError, OSError, sqlite3.Error):
        if args.action == "hook":
            print(json.dumps({"systemMessage": "StayOnSpec: check unavailable. Review settings and input."}))
        else:
            sys.exit("StayOnSpec: check configuration, syntax and private data directory permissions.")


if __name__ == "__main__":
    main()
