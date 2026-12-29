# From request to verified delivery

[Home](../README.md) · [Worked example](../examples/csv-export/README.md) · [Handoff](handoff.md)

Start with one question. **What could the agent get wrong even if every command succeeds?** Use the answer to choose a check.

## Give this to an agent

```text
Use my request to identify the outcome, hard limits and one observable
acceptance check. Reuse evidence you already have.

For a change, check the current behavior where safe. Try the smallest
authorized change and repeat the check on the result. Verify one nearby
behavior that must stay intact. Inspect the first item before scaling.

If a limit would be crossed, hold that step and explain the options.
Preserve completed work. Tell me what you verified, what remains unknown
and whether I need to decide anything. Keep routine checks quiet.
```

## Choose how much checking the task needs

| Task | Enough to proceed |
|---|---|
| A lookup with one reliable source | Check the current source and answer directly. |
| A change to an artifact | Try the affected case and one case that should keep working. Inspect the saved result. |
| A costly, external or hard-to-reverse action | Confirm authority, target, data path, budget and recovery options before acting. Use a safe preview if available. |
| An interrupted task | [Reconcile the handoff](handoff.md) with live state before retrying anything. |
| A claim that one method is better | [Define a comparison](experiment.md) before collecting results. |

When several rows apply, combine the relevant checks. A small trial still needs authorization. Never reproduce a harmful action just to establish a baseline.

## Make each decision explicit

Use the existing task plan. Write down only what a later decision depends on.

| Decision | Evidence to look for | If it is missing or contradicts the plan |
|---|---|---|
| **1. What counts as done?** | One observable outcome, a constraint that must hold, and the intended recipient or destination. | Resolve ambiguities from the request. Ask only if the answer changes scope, cost, permission or acceptance. |
| **2. What might explain the problem?** | Current behavior and a prediction that could be wrong. For example, only names containing commas shift the next column. | Check the input, revision and consumer. If the baseline is unavailable, record that limit. |
| **3. Did the change work?** | Repeat the same check on the first planned item. Check a case that previously worked. | If the prediction fails, revise the explanation. If an existing behavior breaks, stop expansion and fix it within scope. |
| **4. Can the rest proceed?** | Observed settings match the plan, quality limits hold and the remaining cost fits the budget. | Pause the affected operation. Keep valid negative observations. Get approval before changing a limit or substituting a target. |
| **5. What can we claim?** | The current artifact, at the requested destination, passes each required check. | Resolve gaps you can address. Identify any failed, blocked or unverified requirement explicitly. |

For a new artifact, a known example and an invalid case can establish what the check should accept and reject. For a report, trace a headline value to its source and check each place the value appears.

## Keep a short record when it matters

For a multi-step task, keep the record with the task and include the revision. A routine reply rarely needs the table. Here is the decision on the [first patch](../examples/csv-export/partial.csv).

| Requirement | Check and observation | Decision |
|---|---|---|
| A comma stays inside the company name. | The first record parses into two fields with the expected values. | Pass for that record. |
| Inactive accounts stay in the export. | The inactive record is missing. | Hold delivery and repair the regression. |

After a correction, update the affected requirements and repeat both checks on the [new revision](../examples/csv-export/revised.csv). Carry the other limits forward. On resumption, match evidence to the current revision and avoid duplicating active work.

## Improve the next run

When a mistake recurs, identify the earliest safe check that would have caught it. Save a small failing example and a similar case where the agent should proceed quietly. Try the check on fresh tasks before adding it to every prompt. Remove redundant checks when a cheaper one provides the same evidence.
