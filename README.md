# How to Work with Agents

A practical guide to giving coding agents a task, catching mistakes early, and checking what they deliver.

[Give a task](guides/define-the-task.md) · [Steer a long run](guides/steer-long-tasks.md) · [Verify the result](guides/verify-results.md) · [StayOnSpec](tools/stayonspec/README.md)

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

The most useful line is **“Read the saved CSV.”** It tells the agent where to look for evidence of the result you care about. The same idea works for a rendered page, a restored backup, or a completed migration.

## Where to start

| What keeps happening | What to try |
|---|---|
| The agent solves a slightly different problem. | [Give it one example that defines success.](guides/define-the-task.md) |
| A batch runs for hours with the wrong settings. | [Inspect the first planned item before scaling.](guides/steer-long-tasks.md#before-the-batch) |
| After a break, the agent repeats completed work. | [Reconcile the handoff with live state.](guides/steer-long-tasks.md#after-an-interruption) |
| A faster result comes with a hidden trade-off. | [Compare equivalent runs and check quality.](guides/verify-results.md#when-the-agent-claims-a-speedup) |
| The agent says “done” after a tool accepts a request. | [Check the result at its destination.](guides/verify-results.md#what-counts-as-evidence) |

## Reuse the workflow

Start with the smallest change that solves your problem. The guides work with any coding agent and require no installation.

- **For a project** · Merge the [short working agreement](workflows/AGENTS.md) into your existing `AGENTS.md` if your agent reads that file. Keep project-specific restrictions in place.
- **For a handoff** · Copy the [handoff template](workflows/handoff.md) when a task crosses sessions, agents, or a context reset.
- **For a comparison** · Use the [review checklist](guides/verify-results.md#before-you-accept-a-comparison) before relying on a reported gain.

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
