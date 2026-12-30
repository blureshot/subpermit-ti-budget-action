"""Flag incomplete commercial permit exports and valuation outliers."""

import argparse
import csv
import os
import re
import sys
from pathlib import Path


def rows(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        header = reader.fieldnames or []
        if len(set(header)) != len(header) or not set(fields.split()) <= set(header):
            raise ValueError("Missing or duplicate CSV columns")
        count = 0
        for row in reader:
            if None in row or None in row.values():
                raise ValueError("Row width")
            count += 1
            yield reader.line_num, {k: v.strip() for k, v in row.items()}
        if not count:
            raise ValueError("Missing rows")


from decimal import Decimal


def money(value):
    if not re.fullmatch(r"[0-9]{1,15}(?:\.[0-9]{1,2})?", value):
        raise ValueError()
    return Decimal(value)


def check(path):
    cap = money(args.max_valuation)
    if not cap:
        raise ValueError()
    for n, row in rows(path, "permit_id address valuation"):
        for key in ("permit_id", "address", "valuation"):
            if not row[key]:
                yield f"Row {n}: missing {key}"
        if row["valuation"]:
            try:
                value = money(row["valuation"])
                if not 0 < value <= cap:
                    yield f"Row {n}: valuation outside (0, {cap}]"
            except ValueError:
                yield f"Row {n}: invalid valuation"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--max-valuation", default="10000000")
    args = parser.parse_args()
    errors = 0
    try:
        for issue in check(args.path):
            errors += 1
            print("Error:", issue)
    except ValueError as error:
        print(
            "Invalid input:",
            str(error)
            if str(error)
            in ("Missing or duplicate CSV columns", "Row width", "Missing rows", "SLA")
            else "check format and limits",
        )
        errors += 1
    except (OSError, csv.Error, KeyError, RecursionError) as error:
        print("Cannot process input:", type(error).__name__)
        errors += 1
    print(f"Findings: {errors}")
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            print(f"errors={errors}", file=output)
    sys.exit(int(bool(errors)))
