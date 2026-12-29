# A fix that drops a row

[Home](../../README.md) · [Task workflow](../../workflows/task.md) · [Acceptance check](check.py)

The customer needs a CSV with two columns, `company` and `status`, in that order. They also clarified that inactive accounts must stay in the file. Here are the two records we expect.

| company | status |
|---|---|
| Smith, Jones & Co. | active |
| Northwind | inactive |

**Prediction.** A comma in the first company name splits that row into three fields. Correct quoting should restore the first row while preserving the second. The second row is a control. Its name has no comma.

## Read the artifacts

Run each command separately from the repository root with Python 3.9 or newer. The first two commands intentionally return exit code 1. The last returns 0.

```sh
python3 examples/csv-export/check.py examples/csv-export/original.csv
python3 examples/csv-export/check.py examples/csv-export/partial.csv
python3 examples/csv-export/check.py examples/csv-export/revised.csv
```

| Saved export | Company containing a comma | Inactive account | Decision |
|---|---|---|---|
| [Original](original.csv) | Split across fields | Preserved | Reproduce the problem. |
| [First patch](partial.csv) | Preserved | Missing | Hold delivery. A check of the first row alone would pass. |
| [Revision](revised.csv) | Preserved | Preserved | Accept this fixture for the stated CSV reader. |

The check compares parsed fields and record counts. Row order may change. Column order, duplicate records and extra fields matter. Exit code 2 means the file could not be read or the command was used incorrectly.

## Transfer the check to real work

Give the same two records to your exporter. Point the checker at its actual output. Keep the expected records independent of the implementation. If you change the requirements, revise the fixture deliberately and explain why.

These files are synthetic snapshots. The check demonstrates how to detect a regression. It cannot establish that a particular exporter produced the files or that a spreadsheet application displays them correctly.
