# Steer a long task without watching every step

[Home](../README.md) · [Give a task](define-the-task.md) · Next → [Verify the result](verify-results.md)

Suppose an agent needs to migrate 200 documents. It can use one approved worker, must leave the original files intact, and has permission to process each document once. You want to catch a wrong destination before the first write and a bad conversion before the next 199.

## Before the batch

1. **Check the route.** Identify where the worker runs, where it fetches dependencies and where the output goes. A local helper can download a large file before a remote job starts. If the approved route is unavailable, pause that step and describe the alternatives.
2. **Use the first planned item.** Check the actual worker, converter version and destination from the run record. Open the resulting document. Inspect something the conversion might silently lose, such as the last row of a table.
3. **Decide whether to expand.** Continue if the agreed conditions held and the output passed its check. If the worker used an unexpected destination, pause further writes, identify the affected items and report the discrepancy. Leave the originals intact.

A first item is a chance to catch a systematic mistake. It cannot establish that every layout converts correctly. Include the first item in the final accounting.

## While work is running

Keep updates tied to decisions. For routine progress, a count and a verified observation are enough. Surface a conflict before spending the rest of the budget.

> The approved worker is unavailable. The fallback would download the source documents to a different machine. I’ve held the transfer and can still check the manifest for missing IDs.

A faster fallback needs permission if it changes a hard limit. “Continue” carries forward the existing limits.

## After an interruption

Treat the [handoff](../workflows/handoff.md) as a starting point. Check live jobs and saved outputs by stable ID. A missing receipt can mean the worker finished just before the connection dropped.

| ID | Current evidence | Action under a missing-only instruction |
|---|---|---|
| A | The output opens and matches the requested revision. | Keep it. |
| B | The worker reports an active job. | Leave it running. |
| C | The manifest includes it. There is no attempt, job or output. | Start it once on the approved worker. |
| D | A write was acknowledged. The output cannot be confirmed. | Look up the operation ID. Hold a retry until the state is known. |

If the agent had instead been told to **inspect only**, it could report C as missing but could not launch it. Evidence identifies a gap. Permission determines the next action.

## After a context reset

```text
Recover the original task and the latest changes to it.
Check the current worker, revision and output IDs against the handoff.
Keep completed work, leave active jobs alone and investigate unknown IDs.
Continue only the missing work I authorized. Report conflicts before retrying.
```

A useful checkpoint survives a restart without copying the entire chat. Record what changed, what was verified and the next permitted action. Keep private links and run identifiers in the authorized workspace.
