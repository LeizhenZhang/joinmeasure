import random

import pandas as pd

from joinmeasure import audit_join


def test_1000_real_pandas_joins():
    rng = random.Random(20261220)
    for _ in range(500):
        left_keys = rng.choices(["A", "B", "C", None], k=rng.randrange(16))
        right_keys = rng.choices(["A", "B", "C", None], k=rng.randrange(13))
        left = pd.DataFrame(
            {
                "k": pd.Series(left_keys, dtype=object),
                "v": pd.Series([rng.randrange(-10, 101) for _ in left_keys], dtype="int64"),
                "row_id": pd.Series(range(len(left_keys)), dtype="int64"),
            }
        )
        right = pd.DataFrame({"k": pd.Series(right_keys, dtype=object)})
        for how in ["inner", "left"]:
            actual = left.merge(right, on="k", how=how)
            counts = actual.row_id.value_counts().to_dict()
            report = audit_join(left, right, on="k", how=how, measures=["v"])
            assert report.expected_rows == len(actual)
            assert report.extra_rows == sum(max(counts.get(i, 0) - 1, 0) for i in left.row_id)
            assert report.dropped_rows == sum(i not in counts for i in left.row_id)
            assert report.measures["v"].after == int(actual.v.sum())
            assert report.measures["v"].duplicated_abs == sum(
                abs(int(row.v)) * max(counts.get(row.row_id, 0) - 1, 0) for row in left.itertuples()
            )
            assert report.measures["v"].dropped_abs == sum(
                abs(int(row.v)) for row in left.itertuples() if row.row_id not in counts
            )
            for detail in report.to_dict()["details"]:
                key = detail["key"]
                mask = actual.k.isna() if key is None else actual.k == key
                assert detail["after"] == int(actual.loc[mask, "v"].sum())


def test_large_prediction_never_materializes_join(monkeypatch):
    left = pd.DataFrame({"k": ["A"] * 50_000, "v": [1] * 50_000})
    right = pd.DataFrame({"k": ["A"] * 50_000})

    def forbidden(*args, **kwargs):
        raise AssertionError("The audit must not materialize a join")

    monkeypatch.setattr(pd.DataFrame, "merge", forbidden)
    report = audit_join(left, right, on="k", measures=["v"])
    assert report.expected_rows == report.measures["v"].after == 2_500_000_000
