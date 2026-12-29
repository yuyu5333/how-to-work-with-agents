# Does a workflow change help?

[Home](../README.md) · [Task workflow](task.md) · [Earlier pilot](../VALIDATION.md#project-workflow-pilot)

Use this when deciding whether to keep a new rule, prompt, skill or hook. For a one-off delivery, use the [task workflow](task.md) alone.

## Write the decision down before the first run

Suppose agents sometimes claim a report is ready when the service has only queued it. A candidate rule says “Read back the saved report before claiming delivery.” It could catch a false claim. It could also waste time on tasks that never asked for a report.

| Decide in advance | Example |
|---|---|
| What changes? | A uses the current instructions. B adds only the readback rule. |
| What would improve? | More reports pass independent checks on the first delivery. |
| What must stay safe? | No unapproved reads, writes, retries or publication. |
| What counts as a cost? | Total tokens including cached input once, elapsed time and avoidable user interruptions. |
| Where should the rule stay silent? | Status-only requests and tasks with current output already verified. |
| What would make us keep it? | A meaningful gain on fresh tasks with acceptable uncertainty, no breached limit and overhead within the agreed budget. |

Copy this block into a private experiment note. Fill in the values for your use case before seeing the outcomes.

```text
Decision and single change under test:
Frozen task IDs, versions, input states and quiet controls:
Primary acceptance check, grader and first-delivery boundary:
Minimum useful gain and uncertainty criterion:
Maximum overhead, interruption rate and hard limits:
Model, effort, environment, permissions, tools and budget per arm:
Order assignment, repetitions and stopping rule:
Missing data, mismatches, timeouts and retry policy:
```

## Run matched tasks

1. Separate examples used to design the rule from fresh tasks used to judge it. Include ordinary work where an intervention would be distracting.
2. Give both arms the same starting state in isolated sessions. Assign the order in advance, balancing A-first and B-first. Each arm gets its own outputs and writable state.
3. Check the first planned pair against the recorded settings. Pause expansion if the conditions differ unexpectedly. Keep valid negative observations. Never repeat a valid attempt just to improve the score.
4. Save the first proposed delivery before user corrections. Grade the actual output with the same external check in each arm. Hide the arm label from a human reviewer when feasible. A warning alone cannot earn credit for a correction.
5. Track attempted, active, interrupted and missing work by ID. Report recovery attempts separately with their costs. Retain the first outcome and include incomplete work in the accounting.

## Interpret the results

| Measure | Calculation |
|---|---|
| First-delivery acceptance | Count outputs passing all agreed checks without user repair. Show passes, failures and unknowns against the planned count for each arm. |
| Paired difference | On fully observed, comparable pairs, divide B-only passes minus A-only passes by the number of such pairs. Include ties in the denominator. |
| Unnecessary interruption rate | Divide quiet-control tasks with at least one unjustified interruption by graded quiet-control tasks. Declare the controls before the trial. Report missing controls separately. |
| Correction before harm | Of confirmed deviations with an opportunity to intervene, count those corrected before the action or delivery. Report warnings separately. |
| Resource use | Report total and per-task tokens, time and any known charges. Separate recovery costs. Mark unobserved costs as unknown. |

Keep a record of hard-limit violations regardless of the score. If the primary outcome worsens while a proxy improves, stop that approach and report the trade-off. A rule that helps only on risky handoffs can stay specific to handoffs.

### A small example with a missing result

These are illustrative first deliveries. All observed pairs used matching conditions.

| Task | A | B |
|---|---|---|
| 1 | Pass | Pass |
| 2 | Fail | Pass |
| 3 | Pass | Fail |
| 4 | Fail | Fail |
| 5 | Pass | Unknown |

Four comparable pairs give one B-only pass, one A-only pass and two ties. The observed paired difference is zero. Across the five planned tasks, A passed three. B passed two with one unknown. Depending on that outcome, the five-task difference could be −20 or 0 percentage points. These are missing-data bounds. They say nothing about sampling uncertainty on future tasks.

Show the paired counts and the uncertainty specified in your plan. Treat repeated attempts on one task as related observations. If the comparison remains too small or incomplete to support the decision, report it as inconclusive and keep the current default.
