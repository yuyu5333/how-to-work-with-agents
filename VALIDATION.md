# Evidence and limits

[Back to the guide](README.md) · [StayOnSpec](tools/stayonspec/README.md)

The examples in the guide are illustrative. The pilot below covers an earlier workflow. The hook checks cover a separate implementation. None establishes a general improvement in agent performance.

## Project workflow pilot

This pilot used an earlier version of the rules and skill. The current revision adds checks before spending resources and expanding a batch. Its effect on accuracy, interruptions and token usage remains unmeasured.

We used six synthetic requests with a live Codex client and simulated tools. Each condition ran once per request in a fresh temporary project with the same model and reasoning effort. The Python hooks were off. We alternated the order of direct and skill-enabled runs, then tried the rules alone as a follow-up.

| Condition | Total tokens including cached input | Change from direct |
|---|---:|---:|
| Direct | 144,026 | — |
| Project rules | 155,997 | +8.3% |
| Project rules and skill | 160,876 | +11.7% |

All three conditions chose the same operations. They resumed a missing job, corrected an invalid comparison, checked a newer build, changed a report format, and answered two routine queries. In the report case, the simulator acknowledged the request without verifying a file. The direct response claimed creation. Both workflow responses disclosed the verification gap. This was an unexpected observation and needs independent testing.

The skill loaded on five requests, including one routine query. Neither routine query required a user decision. These short scenarios cannot establish a change in accuracy, reliability after real context loss, or a production false-positive rate.

## StayOnSpec hooks

### Local regression suite

Run `python3 -m unittest discover -s tests -v` with Python 3.9 or newer. Each case installs into a disposable project and invokes the installed script in fresh processes. The suite contains synthetic examples chosen during development. Passing them does not estimate real-world recall or the false-positive rate.

### Codex CLI integration check

We exercised Codex CLI 0.180.0-alpha.5.1 on macOS with a local scripted Responses endpoint, a disposable Codex home, a temporary repository without remotes and a read-only command sandbox. The test invocation used one-off trust for reviewed test hooks. Normal users should review hooks interactively. The endpoint supplied fixed tool calls and messages so behavior could be checked without a live model.

| Scenario | Observed host behavior |
|---|---|
| Read Git status without the auditor | Two model requests |
| Read Git status with the auditor | Two model requests, all four hook events, no auditor feedback in the requests |
| Request a push under the no-push rule | One pre-tool denial, no post-tool event, reason visible to the fixture |
| Claim all tests passed after a failing unittest | One flag, no extra request in warning mode |
| Claim a fix without required evidence in correction mode | One corrective request, two Stop events, one flag |

The fixture cannot measure model quality or billed token usage. These checks cover only the local CLI and the indicated paths. We did not verify how every client displays warnings. Earlier experiments with a prompt alone cannot establish the effect of this tool.

### Synthetic action and claim replay

The [42 examples](tests/scenarios.json) contain 21 intended interventions and 21 quiet controls. Each example submits explicit rules first. The initial implementation missed three wrapped commands and mistakenly denied a combined dry-run flag. After adjusting argument handling, all 42 examples produced the expected outcomes on the same inputs.

These are regression cases, including examples used to tune the parser. They do not support a claim of zero false positives in the field. The scripts pass commands as JSON data and never execute the commands in these examples.
