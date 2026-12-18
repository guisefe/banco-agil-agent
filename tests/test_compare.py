from typing import Any

import pytest

from evaluation.compare import compare


def report(*flags: bool) -> dict[str, Any]:
    return {
        "mode": "local",
        "dataset_sha256": "sample",
        "results": [
            {"case": {"id": str(i)}, "passed": flag} for i, flag in enumerate(flags)
        ],
    }


def test_pair_by_id() -> None:
    after = report(True, False, True, False)
    after["results"].reverse()
    assert compare(report(False, True, True, False), after) == {
        "fixed": 1,
        "regressed": 1,
        "still_failed": 1,
        "still_passed": 1,
    }


def test_reject_different_dataset() -> None:
    with pytest.raises(ValueError):
        compare(report(True), report(False, True))
