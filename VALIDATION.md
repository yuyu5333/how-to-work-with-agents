# Validation

## Local regression suite

Run `python3 -m unittest discover -s tests -v` with Python 3.9 or newer. Each case installs into a disposable project and invokes the installed script in fresh processes. The suite contains synthetic examples chosen during development. Passing them does not estimate real-world recall or the false-positive rate.

## Codex CLI integration check

We exercised Codex CLI 0.180.0-alpha.5.1 on macOS with a local scripted Responses endpoint, a disposable Codex home, a temporary repository without remotes and a read-only command sandbox. The test invocation used one-off trust for reviewed test hooks. Normal users should review hooks interactively. The endpoint supplied fixed tool calls and messages so behavior could be checked without a live model.

| Scenario | Observed host behavior |
|---|---|
| Read Git status without the auditor | Two model requests |
| Read Git status with the auditor | Two model requests, all four hook events, no auditor feedback in the requests |
| Request a push under the no-push rule | One pre-tool denial, no post-tool event, reason visible to the fixture |
| Claim all tests passed after a failing unittest | One flag, no extra request in warning mode |
| Claim a fix without required evidence in correction mode | One corrective request, two Stop events, one flag |

The fixture cannot measure model quality or billed token usage. These checks cover only the local CLI and the indicated paths. We did not verify how every client displays warnings. Earlier experiments with a prompt alone cannot establish the effect of this tool.
