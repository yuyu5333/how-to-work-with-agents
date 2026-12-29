# Contributing

A good example helps someone recognize a failure early. Start with one decision the agent got wrong or one check that prevented a mistake.

## Share a case

Include the intended outcome, the constraint that mattered, the first observable sign of trouble and the smallest check that would catch it. Add a nearby case where the agent should continue quietly. Replace private details with fictional names and small synthetic inputs. Label illustrative numbers clearly.

Write in English. Keep reusable guidance in `guides/`, copyable templates in `workflows/`, agent skills in `skills/` and tool implementations in `tools/`. Link the change from the relevant guide. Check local links and run any runnable examples before submitting.

For an [executable example](examples/csv-export/README.md), include the expected failure, a nearby behavior that should stay intact and the evidence needed to accept a revision. To recommend a new default across tasks, [plan a comparison](workflows/experiment.md) and distinguish observations used to design the rule from independent checks.

## Change StayOnSpec

Read the [tool documentation](tools/stayonspec/README.md). Include a regression case for a failure and a quiet control when changing a rule. Use disposable directories and synthetic events. Run the suite from the repository root.

```sh
python3 -m unittest discover -s tests -v
```

Keep the [validation notes](VALIDATION.md) clear about what was tested and which claims remain unverified. A regression test alone cannot establish a production error rate.
