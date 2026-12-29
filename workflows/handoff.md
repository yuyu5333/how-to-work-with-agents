# Handoff template

[Home](../README.md) · [How to resume safely](../guides/steer-long-tasks.md#after-an-interruption)

Copy the block into a private task note. Delete empty fields. Keep credentials, customer data and raw logs out of the note.

```text
Outcome and acceptance check:
Original limits and later changes:
Approved target, revision and remaining budget:
Current explanation and what would disprove it:
Verified outputs and evidence:
Active operations and stable IDs:
Missing work:
Unknown state or blockers:
Next authorized action:
```

## Example

```text
Outcome and acceptance check: Convert four documents. Check every final table.
Original limits and later changes: Preserve originals. One attempt per document.
Approved target, revision and remaining budget: Worker A, converter v2, one start.
Current explanation and what would disprove it: D may have finished. Check receipt 43 for a failed write.
Verified outputs and evidence: A opened successfully. Its last row matches.
Active operations and stable IDs: B is running as job 42.
Missing work: C has no job, attempt or output.
Unknown state or blockers: D returned receipt 43. The output is unconfirmed.
Next authorized action: Recheck live state, start C if still absent, inspect 43.
```

If the note disagrees with the live system, resolve the affected IDs before acting. A handoff cannot expand the user’s authorization.
