# joinmeasure

Quantify per-key duplication and loss before a pandas equality join. The audit
keeps duplicated and dropped amounts separate, including when their net effect
cancels. It leaves both input tables unchanged and never creates the expanded
join result.

```python
import json
import pandas as pd
from joinmeasure import audit_join

orders = pd.DataFrame({"order_id": ["A", "B"], "amount": [100, 20]})
tags = pd.DataFrame({"order_id": ["A", "A"], "tag": ["VIP", "Premium"]})
report = audit_join(orders, tags, on="order_id", how="inner", measures=["amount"])
print(report)
assert report.expected_rows == 2
assert report.extra_rows == report.dropped_rows == 1
assert report.measures["amount"].before == 120
assert report.measures["amount"].after == 200
assert report.measures["amount"].net_delta == 80
assert report.measures["amount"].duplicated_abs == 100
assert report.measures["amount"].dropped_abs == 20
assert json.loads(report.to_json())["expected_rows"] == 2
```

The report shows duplicated amount +100, dropped amount -20 and net difference
+80. With amounts 100 and 100, the net difference is zero while the same rows
are still duplicated and dropped.

## Local installation

This is a local development release. Build and install its wheel:

```sh
python -m pip install build
python -m build
python -m pip install dist/joinmeasure-0.1.0-py3-none-any.whl
```

## API and supported inputs

`audit_join(left, right, *, on, measures, how="inner", null_keys="match")` accepts
pandas DataFrames with one shared string or integer key column and one or more
left-side integer measure columns. Use integer minor units for money. Measures
cannot contain missing values, booleans, floats or numeric strings. Duplicate
column names, repeated measures and mixed string/integer key types are rejected.
Totals use Python integers to avoid fixed-width integer overflow.

`how` supports `inner` and `left`. With `null_keys="match"`, missing keys match
one another, following pandas' equality-join behavior. `null_keys="error"`
rejects missing keys in either table. Categorical, datetime and composite keys
are outside this release's supported contract. Null integer keys can use pandas'
nullable `Int64` dtype to preserve integer key values.

The report contains predicted row counts, unmatched left rows and a
`MeasureSummary` for each measure. `duplicated_delta` and `dropped_delta` are
signed changes. Their `*_abs` counterparts sum the absolute contributions of
individual affected left rows, so opposite amounts within one key remain visible.

`report.to_dict()` and `report.to_json()` include summary and details with native
JSON numbers and nulls. `report.to_dataframe()` gives one row per left key and
measure. Details sort by duplicated-plus-dropped absolute impact, then first left
key appearance, then declared measure order. Keys never need to be compared with
one another for sorting. `report.assert_preserved()` raises
`JoinPreservationError` whenever a left row would be counted zero or multiple
times, including zero-amount rows.

When the business rule requires a unique right key, pandas'
`merge(validate="m:1")` can enforce it directly. This report supports cases where
repeated matching is permitted and its amount or weight impact needs inspection.
Means, ratios and distinct counts need separate analysis.

## Development

```sh
python -m pip install -e '.[dev]'
python -m pytest -q
ruff check src tests examples
python examples/orders.py
python examples/benchmark_weights.py
```

The suite compares actual joins for 500 seeded table pairs across two join
modes. A separate 50,000-row-per-side test predicts 2,500,000,000 output rows
while making a real merge an error. See the local validation report for tested
Python and pandas versions and measured audit time and memory.

Licensed under the MIT License. See [LICENSE](LICENSE). No remote publication has been
performed for this local release.

Source: https://github.com/LeizhenZhang/joinmeasure
