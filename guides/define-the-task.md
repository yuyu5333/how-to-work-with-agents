# Give the agent a task it can check

[Home](../README.md) · Next → [Steer a long task](steer-long-tasks.md)

“Fix the CSV export” describes a symptom. The agent still has to guess which consumer failed, which behavior must stay stable, and how to tell whether the patch worked.

## Work backward from one example

Write down the first thing you would check if a teammate handed you the result. For the [export example](../README.md#try-this-on-your-next-task), it takes one record and a reader.

| Field | Input | Value after export and readback |
|---|---|---|
| company | Smith, Jones & Co. | Smith, Jones & Co. |
| status | active | active |

A check for the company name alone can miss a shifted column. A check for quotation marks can pass even when the consumer reads the wrong values. The row above tests the behavior that matters.

Here is a small acceptance check for a fixture containing just that record. Run it against the actual exported file. Adjust the header check to match your existing schema.

```python
import csv
from pathlib import Path

with Path("export.csv").open(encoding="utf-8", newline="") as stream:
    reader = csv.DictReader(stream)
    assert reader.fieldnames == ["company", "status"]
    assert list(reader) == [{"company": "Smith, Jones & Co.", "status": "active"}]
```

This covers one CSV reader and one input. If the user depends on a particular spreadsheet application, opening the file in that application is a separate check.

## Keep the request short

```text
Deliver [the result] for [the person or system using it].
Preserve [behavior that must stay unchanged].
Work within [authorized environment, budget and publication limits].
Prove it by [one observable check on the delivered result].
If [a limit would be crossed], pause that step and explain the options.
```

Leave implementation choices open when they have no bearing on the outcome. A missing detail deserves a question when the answer changes a requirement, a permission, or a costly decision.

## Handle a correction

Halfway through the task, the user adds “Include inactive accounts too.” Extend the fixture with an inactive record. Keep the existing header, the comma case and the local-only instruction. Replace the one-row expectation above with the [two-record check](../examples/csv-export/README.md) and run it on the revised output.

A useful progress update is short enough to expose a misunderstanding early.

> I’ll include inactive accounts in the same export. I’ll check both records after reading the file back and keep the patch local.

For recurring constraints, merge the [working agreement](../workflows/AGENTS.md) into your project instructions. Keep one-off examples with their task.
