import json

import pandas as pd
import pytest

from joinmeasure import audit_join


@pytest.mark.parametrize("how", ["inner", "left"])
@pytest.mark.parametrize(
    "left_keys,right_keys", [([], []), ([], ["A"]), (["A"], []), (["A", "B"], ["C"])]
)
def test_empty_and_unmatched(how, left_keys, right_keys):
    left = pd.DataFrame(
        {
            "k": pd.Series(left_keys, dtype=object),
            "v": pd.Series([1] * len(left_keys), dtype="int64"),
        }
    )
    right = pd.DataFrame({"k": pd.Series(right_keys, dtype=object)})
    expected = left.merge(right, on="k", how=how)
    report = audit_join(left, right, on="k", how=how, measures=["v"])
    assert report.expected_rows == len(expected)
    assert report.measures["v"].after == int(expected.v.sum())


def test_nulls_nullable_and_python_integers():
    left = pd.DataFrame(
        {
            "k": pd.Series([None, float("nan"), pd.NA, "A"], dtype=object),
            "v": pd.Series([2**62, 2**62, 2**62, 1], dtype="Int64"),
        }
    )
    left.index = [0, 0, 0, 0]
    right = pd.DataFrame({"k": pd.Series([None, pd.NA], dtype=object)})
    original_left, original_right = left.copy(deep=True), right.copy(deep=True)
    report = audit_join(left, right, on="k", measures=["v"])
    assert report.expected_rows == 6
    assert report.measures["v"].after == 6 * 2**62
    assert report.measures["v"].before == 3 * 2**62 + 1
    assert report.to_dict()["details"][0]["key"] is None
    assert report.to_dict()["details"][0]["key_type"] == "null"
    assert json.loads(report.to_json())
    pd.testing.assert_frame_equal(left, original_left)
    pd.testing.assert_frame_equal(right, original_right)
    with pytest.raises(ValueError, match="null"):
        audit_join(left, right, on="k", measures=["v"], null_keys="error")


@pytest.mark.parametrize("values", [[1.0], [True], ["1"], [pd.NA]])
def test_reject_noninteger_measures(values):
    with pytest.raises(ValueError):
        audit_join(
            pd.DataFrame({"k": ["A"], "v": values}),
            pd.DataFrame({"k": ["A"]}),
            on="k",
            measures=["v"],
        )


@pytest.mark.parametrize(
    "kwargs",
    [
        {"measures": []},
        {"measures": ["v", "v"]},
        {"measures": ["k"]},
        {"measures": ["missing"]},
        {"measures": ["v"], "how": "outer"},
        {"measures": ["v"], "null_keys": "ignore"},
    ],
)
def test_reject_invalid_arguments(kwargs):
    with pytest.raises(ValueError):
        audit_join(
            pd.DataFrame({"k": ["A"], "v": [1]}), pd.DataFrame({"k": ["A"]}), on="k", **kwargs
        )


def test_reject_duplicate_columns_and_mixed_keys():
    with pytest.raises(ValueError, match="duplicate"):
        audit_join(
            pd.DataFrame([[1, 1]], columns=["k", "k"]),
            pd.DataFrame({"k": [1]}),
            on="k",
            measures=["k"],
        )
    with pytest.raises(ValueError, match="key"):
        audit_join(
            pd.DataFrame({"k": ["A", 1], "v": [1, 1]}),
            pd.DataFrame({"k": [1]}),
            on="k",
            measures=["v"],
        )


def test_stable_ties_and_integer_keys():
    left = pd.DataFrame(
        {"k": pd.Series(["B", None, "A"], dtype=object), "v": [1, 1, 1], "w": [1, 1, 1]}
    )
    report = audit_join(
        left, pd.DataFrame({"k": pd.Series([], dtype=object)}), on="k", measures=["w", "v"]
    )
    assert [(r["key"], r["measure"]) for r in report.to_dict()["details"]] == [
        (k, m) for k in ["B", None, "A"] for m in ["w", "v"]
    ]
    large = audit_join(
        pd.DataFrame({"k": [1], "v": [2**100]}), pd.DataFrame({"k": [1, 1]}), on="k", measures=["v"]
    )
    assert large.measures["v"].after == 2**101
