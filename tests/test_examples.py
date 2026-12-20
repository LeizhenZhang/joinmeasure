import json

import pandas as pd
import pytest

from joinmeasure import JoinPreservationError, audit_join


@pytest.mark.parametrize(
    "amount_b,keys,after,preserved",
    [
        (100, ["A", "A"], 200, False),
        (20, ["A", "A"], 200, False),
        (20, ["A", "B"], 120, True),
    ],
)
def test_roadmap_examples(amount_b, keys, after, preserved):
    left = pd.DataFrame({"order_id": ["A", "B"], "amount": [100, amount_b]})
    right = pd.DataFrame({"order_id": keys})
    report = audit_join(left, right, on="order_id", measures=["amount"])
    assert report.input_rows == report.expected_rows == 2
    assert report.measures["amount"].after == after
    assert report.preserved is preserved
    assert json.loads(report.to_json())["expected_rows"] == 2
    assert len(report.to_dataframe()) == 2
    assert "Join Measure Audit" in str(report)
    if preserved:
        report.assert_preserved()
    else:
        with pytest.raises(JoinPreservationError):
            report.assert_preserved()
        assert report.extra_rows == report.dropped_rows == 1
        assert report.measures["amount"].duplicated_abs == 100
        assert report.measures["amount"].dropped_abs == amount_b


def test_cancellation_and_missing_zero_still_fail():
    left = pd.DataFrame({"k": ["A", "A", "B"], "amount": [100, -100, 0]})
    right = pd.DataFrame({"k": ["A", "A"]})
    report = audit_join(left, right, on="k", measures=["amount"])
    assert report.measures["amount"].net_delta == 0
    assert report.measures["amount"].duplicated_abs == 200
    assert report.extra_rows == 2 and report.dropped_rows == 1
    with pytest.raises(JoinPreservationError):
        report.assert_preserved()


def test_multimeasure_and_left_join():
    left = pd.DataFrame({"task_id": ["A", "B"], "amount": [100, 20], "weight": [1, 1]})
    right = pd.DataFrame({"task_id": ["A", "A"]})
    report = audit_join(left, right, on="task_id", how="left", measures=["amount", "weight"])
    assert (report.expected_rows, report.extra_rows, report.dropped_rows) == (3, 1, 0)
    assert report.unmatched_left_rows == 1
    assert report.measures["weight"].after == 3
    assert report.measures["amount"].after == 220
