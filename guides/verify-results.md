# Verify the result

[Home](../README.md) · [Steer a long task](steer-long-tasks.md) · [Evidence and limits](../VALIDATION.md)

Before accepting “done,” ask what observation would prove the claim wrong. Then make the smallest check that could expose that failure.

## What counts as evidence

| Claim | A useful check | What a weaker signal tells you |
|---|---|---|
| “The export is fixed.” | Read the [saved CSV](define-the-task.md) and compare fields with the fixture. | A successful export call tells you the process returned. |
| “The backup is ready.” | Restore a sample from the requested destination into an authorized scratch location. | A local archive shows a copy exists nearby. |
| “The new version is live.” | Check the served revision and exercise the changed flow from the intended client. | A deployment receipt shows the request was accepted. |
| “The report is updated.” | Open the delivered version and check the summary and every affected table. | A source edit shows the draft changed. |
| “The bug is fixed.” | Reproduce the original failure, then repeat the same check on the revision being delivered. | An unrelated passing test shows that path still works. |

If you lack access to the destination, name the last confirmed step and the specific check that remains. Continue other work that fits the existing permissions.

## When the agent claims a speedup

Consider an illustrative change to a search service. The user wants a faster first request without losing results. All measurements below cover the same request from submission to the full response.

| Version | Cache at start | Time | Expected records returned |
|---|---|---:|---:|
| Original | Cold | 200 ms | 100/100 |
| Revised | Warm | 80 ms | 100/100 |
| Revised | Cold | 180 ms | 95/100 |

The tempting headline is “60% faster.” It compares different cache states. For the two cold requests, latency fell by 10% and five expected records disappeared. One sample cannot establish a typical gain. The user’s quality requirement already failed.

An agent can report both findings in two sentences.

> The revised first request took 180 ms versus 200 ms, but it omitted five records. I paused the rollout and will trace the missing IDs before recommending a change.

## Before you accept a comparison

- State the primary outcome and any non-negotiable quality limits.
- Match task IDs, inputs, environment, cache state and timing boundaries. Identify the single intended change.
- Check observed settings on the first pair before expanding. Retain valid negative results.
- Show both denominators. Separate unmatched items, retries and interrupted runs. Account for their costs where known.
- Report uncertainty and any missing costs. A smaller prompt alone cannot establish lower total token usage.

For an agent evaluation, include the share of tasks accepted on the first delivery, errors caught before a costly action, unnecessary interruptions and total tokens per task. Keep the same model, effort, permissions and budget across conditions.

## A useful final answer

```text
The CSV now preserves the company name and status on readback.
The export tests passed on the revised patch. I checked both active and
inactive records with a standard CSV reader. Spreadsheet import is unverified.
The patch remains local.
```

That answer tells the user which result they can rely on and where an independent check would still help.
