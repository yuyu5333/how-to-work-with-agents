# How to Work with Agents

A practical guide to giving coding agents a task, catching mistakes early, and checking what they deliver.

[Copy the workflow](workflows/task.md#give-this-to-an-agent) · [Run the example](examples/csv-export/README.md) · [Compare two approaches](workflows/experiment.md) · [StayOnSpec](tools/stayonspec/README.md)

## The workflow

Start with the mistake you would most regret discovering at the end. Move the check for it to the earliest point where the evidence exists.

| When | Ask | Act |
|---|---|---|
| [Define the task](guides/define-the-task.md) | What must the user be able to do? | Name one observable result and the limits that must hold. |
| [Check the starting point](workflows/task.md#make-each-decision-explicit) | What do we expect to see if our explanation is right? | Observe the current behavior where safe. Pick a nearby case that already works. |
| [Try one change](guides/steer-long-tasks.md#before-the-batch) | Did it fix the problem and preserve the working case? | Inspect the first planned item before committing the remaining budget. |
| [Verify delivery](guides/verify-results.md) | Does the delivered version work where the user needs it? | Test the actual result. Fix gaps within scope and disclose anything unverified. |
| [Learn from a miss](workflows/experiment.md) | Would an earlier check have helped without interrupting ordinary work? | Save a failing example and a quiet control. Compare on fresh tasks before changing defaults. |

For a simple lookup, check the source and answer. For a costly action, verify the target and permission before spending resources. Use the [full workflow](workflows/task.md) when the decision warrants it.

## Try this on your next task

An agent fixes a CSV exporter. The tests pass. A customer opens the file and finds that every company name containing a comma has shifted the remaining columns.

One example in the request gives the agent a way to catch that mistake before handing you the patch.

```text
Fix the CSV export so a company name containing a comma stays in one field.
Keep the column order and existing public API. Leave the patch local.

Export a record for "Smith, Jones & Co." with status "active".
Read the saved CSV with a standard CSV reader. Check that the name is
intact and the status still appears under "status".

Run the existing export tests. Tell me what you verified and what remains
untested. Ask before changing the file format.
```

The most useful line is **“Read the saved CSV.”** Now suppose the user adds “Include inactive accounts too.” The first fix preserves the company name but drops the inactive account. A one-row check misses the regression.

[Try all three exports](examples/csv-export/README.md) with the same Python check. The example runs offline with the standard library.

## Reuse the workflow

Start with the smallest change that solves your problem. The guides work with any coding agent and require no installation.

- **For a project** · Merge the [short working agreement](workflows/AGENTS.md) into your existing `AGENTS.md` if your agent reads that file. Keep project-specific restrictions in place.
- **For a handoff** · Copy the [handoff template](workflows/handoff.md) and [reconcile it with live state](guides/steer-long-tasks.md#after-an-interruption) before a retry.
- **For a comparison** · [Check a claimed speedup](guides/verify-results.md#when-the-agent-claims-a-speedup) or [design a paired comparison](workflows/experiment.md) for a proposed rule.

## Tools

### [StayOnSpec](tools/stayonspec/README.md)

An optional companion for Codex. Its [skill](skills/stayonspec/SKILL.md) helps an agent reason through ambiguous retries and conflicting evidence. Its [local Python hooks](tools/stayonspec/README.md#install-for-one-project) check a small set of explicit restrictions and test claims.

With the hooks installed, you can start a request like this.

```text
Audit: no-push, require-tests
Fix the CSV export and leave the changes local.
```

The hooks can deny a direct `git push` and warn when a claim about passing tests lacks evidence. You still need to check the exported file. Keep native permissions and sandboxing enabled.

**Already using StayOnSpec?** Existing installations keep their settings. The original `python3 audit.py` command still works from a checkout of this repository. [Installation and migration notes](tools/stayonspec/README.md#existing-installations)

## Evidence and contributions

The examples are illustrative. Our [validation notes](VALIDATION.md) separate the earlier workflow pilot from hook regression tests and explain what remains unknown.

Have a case where an agent met the written instructions and missed the goal? [Contribute a small, reproducible example](CONTRIBUTING.md).

[MIT license](LICENSE)
