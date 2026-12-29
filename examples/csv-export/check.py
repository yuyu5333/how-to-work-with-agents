"""Check the two-record CSV example with Python's standard reader."""
import argparse
import csv
from collections import Counter
from pathlib import Path


EXPECTED = Counter([("Smith, Jones & Co.", "active"), ("Northwind", "inactive")])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    path = parser.parse_args().export
    try:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = csv.reader(stream, strict=True)
            if next(rows, None) != ["company", "status"]:
                print("FAIL  Expected the company and status columns in that order.")
                return 1
            actual = Counter()
            for index, row in enumerate(rows, 1):
                if len(row) != 2:
                    print(f"FAIL  Record {index} has {len(row)} fields. Expected 2.")
                    return 1
                actual[tuple(row)] += 1
    except csv.Error:
        print("FAIL  Malformed CSV.")
        return 1
    except (OSError, UnicodeError):
        print("UNVERIFIED  Cannot read the export as UTF-8.")
        return 2

    if actual != EXPECTED:
        missing = sum((EXPECTED - actual).values())
        extra = sum((actual - EXPECTED).values())
        print(f"FAIL  Missing records: {missing}. Unexpected records: {extra}.")
        return 1
    print("PASS  Header and both records match.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
