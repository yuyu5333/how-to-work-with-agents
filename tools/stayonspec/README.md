# StayOnSpec

[Back to How to Work with Agents](../../README.md) · [Skill](../../skills/stayonspec/SKILL.md) · [Validation](../../VALIDATION.md)

StayOnSpec is an optional tool for local Codex projects. Use the **skill** to reason through a risky decision and the **hooks** to check a small set of explicit commands and claims. Each works independently.

## Use the skill

Copy [the entire skill directory](../../skills/stayonspec) into `.agents/skills/stayonspec/` in the target project. Check for an existing skill before copying. Start a fresh Codex session. Codex may select the skill automatically, or you can request it explicitly.

```text
Use $stayonspec to resume the migration. Check which jobs already finished.
Run only missing jobs on the approved worker. Leave deployment to me.
```

The skill guides decisions about fallbacks, batches, retries and incomplete evidence. Loading it can consume tokens. It cannot enforce where commands run or how network traffic is routed. Remove only the files you added to uninstall it.

## Try the hooks

The Python hook checks supported commands before they run and flags some completion claims that disagree with observed test results. It runs locally using the standard library and makes no model or network calls. The installer configures only the hooks. The preview targets local Codex CLI on macOS and Linux.

After setup, start a Codex request with this line and your task.

```text
Audit: no-push, require-tests
Fix the parser. Leave the changes local.
```

| What Codex does | What StayOnSpec does |
|---|---|
| Reads a file or runs `git status` | Returns no text |
| Tries a direct `git push origin main` | Denies that call before execution |
| Runs a recognized test command that fails | Records the outcome locally |
| Opens the final reply with “All tests passed.” while that failure is outstanding | Emits one warning |
| Reruns the same check successfully before reporting | Clears that failure |

## Install for one project

Requirements include Python 3.9+ and a local Codex version with command hooks. Review the code before trusting it. Run the installer **from the target project root**. The example assumes two sibling directories.

```sh
git clone https://github.com/yuyu5333/how-to-work-with-agents.git
cd your-project
python3 ../how-to-work-with-agents/tools/stayonspec/audit.py install
```

Open a fresh local Codex CLI session in the target project. Use `/hooks` to review and trust the four StayOnSpec definitions. The project must be trusted too. Check [Codex hook configuration and trust](https://developers.openai.com/codex/hooks/) for your client.

Ask Codex to run `git status` and summarize the result. Then run the following command in a terminal.

```sh
python3 ../how-to-work-with-agents/tools/stayonspec/audit.py status
```

Look for increases in `UserPromptSubmit`, `PreToolUse`, `PostToolUse` and `Stop`. These are aggregate local counters. An empty object means no recorded events. A denied command normally has no corresponding post event. An `unmatched` event did not have a matching prompt record. Check project trust, hook trust and the active client. Installation alone does not establish coverage.

The installer merges handlers into the project's `.codex/hooks.json` and places a versioned copy of the code outside the project. Review the config diff before committing any project settings. Run install again after updating the source and review any changed hooks. No global Codex configuration is changed.

## Existing installations

Installed hooks use a private snapshot. The repository rename leaves that snapshot, its location and your project settings unchanged. Keep your existing checkout directory if commands or scripts refer to it.

If your checkout uses the old HTTPS URL, run these commands inside the checkout to update the remote after checking its name and owner.

```sh
git remote -v
git remote set-url origin https://github.com/yuyu5333/how-to-work-with-agents.git
```

For an SSH remote, use `git@github.com:yuyu5333/how-to-work-with-agents.git`. The [root entry point](../../audit.py) forwards commands to [the standalone script](audit.py) in a full checkout. If you copy a single file, take `tools/stayonspec/audit.py`. Run install and uninstall from the project whose hooks you want to manage.

## Rules

On the first line, write `Audit:` followed by comma-separated rules. The rule set persists for the same session and working directory across turns. After 24 hours of inactivity, a later event expires old session records.

| Rule | Scope |
|---|---|
| `no-push` | Direct Git pushes and simple `env` or `command` forms, except recognized help and dry runs |
| `no-commit` | Direct Git commits, including amend, except recognized help and dry runs |
| `no-edit` | Codex patches, a small set of file commands and simple output redirects |
| `require-tests` | Flag recognized success claims without an observed passing test summary in this turn |
| `reset` | Clear prior restrictions. Use `Audit: reset, no-push` to replace them |

Standalone requests such as “Do not push.” and “Do not commit.” also work. “You may push now.” lifts only the push restriction. Complex natural language, conditional permissions and pasted instructions are outside the supported contract. Reset the rules when switching tasks in the same conversation.

## How it works

1. **UserPromptSubmit** captures explicit rules. Tool output cannot grant permission.
2. **PreToolUse** checks supported Bash and patch requests. A denial returns a short reason to the agent.
3. **PostToolUse** records recognized standalone pytest and unittest summaries. Detected writes invalidate previous evidence. A new turn clears test results.
4. **Stop** checks a small set of opening phrases including “Fixed” and “All tests passed.” A failed test can trigger a warning even without `require-tests`. No tests or missing output cannot establish a pass.

By default a flagged claim produces a host warning, with no automatic continuation. Warning visibility depends on the client. To request one corrective continuation instead, install with `--correct-once`. This may consume additional tokens and allow further actions within your normal permissions. Reinstall without the flag to return to warning mode.

### Limits

- Hooks need host support, trust and successful execution. A disabled, missed or failed hook can leave a call unchecked. Cloud orchestration, other agents and the desktop client have not been validated here.
- The command recognizer is intentionally small. Shell aliases, nested scripts, complex wrappers, many quoting patterns, indirect writes and MCP calls can escape detection. Do not rely on `no-edit` for read-only isolation.
- A passing summary is a heuristic. It does not establish the intended suite, correct revision or integration coverage. Unrecognized output, interrupted commands, concurrent edits and stale evidence can lead to missed or incorrect warnings.
- Quiet checks add a local process and database access. They return no model context. Denials and corrections can change total token usage. There is no established improvement in task accuracy or production false-positive rate.

## Privacy and removal

The script reads hook input in memory. It stores rule names, timestamps, hashes of session scope, turn IDs and test commands, test status, deduplication flags and aggregate counts in a local SQLite database. It does not write raw prompts, transcripts, commands, test output or working directory names to that database. Hashes can be guessed for predictable inputs. Keep the data private. Codex and other hooks have their own data handling.

```sh
python3 ../how-to-work-with-agents/tools/stayonspec/audit.py uninstall
```

Uninstall removes matching handlers from the current project's config. The default private directory `~/.local/share/stayonspec` contains code snapshots and state shared across installations. Remove that directory manually only after uninstalling from all projects. If you use a custom `--data` directory, supply the same path for all management commands. That path will appear in the project hook config.

## Development

Run the regression suite from the repository root.

```sh
python3 -m unittest discover -s tests -v
```

The tests use disposable projects and synthetic inputs. They exercise installation, policy changes, command detection, evidence expiry, concurrent notifications, privacy and removal. See [validation notes](../../VALIDATION.md#stayonspec-hooks) for the difference between these checks and a live client.

[MIT license](../../LICENSE)
