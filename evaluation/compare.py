"""Compare paired local development cases without calling a model."""

import json
from collections import Counter
from pathlib import Path
from typing import Any


def index(report: dict[str, Any]) -> dict[str, Any]:
    rows = report["results"]
    indexed = {row["case"]["id"]: row for row in rows}
    if not rows or len(indexed) != len(rows) or report["mode"] != "local":
        raise ValueError("Expected unique, nonempty local results")
    if any(type(row["passed"]) is not bool for row in rows):
        raise ValueError("Missing pass/fail verdict")
    return indexed


def compare(before: dict[str, Any], after: dict[str, Any]) -> dict[str, int]:
    left, right = index(before), index(after)
    if (
        left.keys() != right.keys()
        or before["dataset_sha256"] != after["dataset_sha256"]
    ):
        raise ValueError("Dataset mismatch")
    counts = Counter({"fixed": 0, "regressed": 0, "still_failed": 0, "still_passed": 0})
    for key, old in left.items():
        new = right[key]
        if old["case"] != new["case"]:
            raise ValueError(f"Changed reference for {key}")
        if old["passed"]:
            counts["still_passed" if new["passed"] else "regressed"] += 1
        else:
            counts["fixed" if new["passed"] else "still_failed"] += 1
    return dict(counts)


if __name__ == "__main__":
    folder = Path(__file__).parent / "results"
    baseline = json.loads((folder / "local-before.json").read_text(encoding="utf-8"))
    current = json.loads((folder / "local-after.json").read_text(encoding="utf-8"))
    print(json.dumps(compare(baseline, current), sort_keys=True))
