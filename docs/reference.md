# API and CLI reference

The import package is `joinmeasure`. The following interfaces are taken from the current source declarations. See the [user guide](guide.md) for input contracts, outcome semantics and operational limits.

## Package exports

```python
from joinmeasure import JoinPreservationError, JoinReport, JoinValidationError, MeasureSummary, audit_join
```

## `JoinPreservationError`

At least one left row would be counted zero or multiple times.

[Implementation source](https://github.com/LeizhenZhang/joinmeasure/blob/main/src/joinmeasure/exceptions.py)

## `JoinReport`

| Field | Annotation |
|---|---|
| `input_rows` | `int` |
| `right_rows` | `int` |
| `expected_rows` | `int` |
| `extra_rows` | `int` |
| `dropped_rows` | `int` |
| `unmatched_left_rows` | `int` |
| `measures` | `dict[str, MeasureSummary]` |
| `details` | `tuple[dict, ...]` |
| `how` | `str` |
| `null_keys` | `str` |

Public methods and properties: `preserved`, `assert_preserved`, `to_dict`, `to_json`, `to_dataframe`.

[Implementation source](https://github.com/LeizhenZhang/joinmeasure/blob/main/src/joinmeasure/report.py)

## `JoinValidationError`

The requested audit is outside the supported input contract.

[Implementation source](https://github.com/LeizhenZhang/joinmeasure/blob/main/src/joinmeasure/exceptions.py)

## `MeasureSummary`

| Field | Annotation |
|---|---|
| `before` | `int` |
| `after` | `int` |
| `net_delta` | `int` |
| `duplicated_delta` | `int` |
| `dropped_delta` | `int` |
| `duplicated_abs` | `int` |
| `dropped_abs` | `int` |

[Implementation source](https://github.com/LeizhenZhang/joinmeasure/blob/main/src/joinmeasure/report.py)

## `audit_join`

```python
audit_join(left: pd.DataFrame, right: pd.DataFrame, *, on: str, measures, how: str='inner', null_keys: str='match') -> JoinReport
```

Predict per-key row and integer-measure effects without creating a join.

[Implementation source](https://github.com/LeizhenZhang/joinmeasure/blob/main/src/joinmeasure/audit.py)

## Implementation modules

- [`joinmeasure.__init__`](https://github.com/LeizhenZhang/joinmeasure/blob/main/src/joinmeasure/__init__.py)
- [`joinmeasure.audit`](https://github.com/LeizhenZhang/joinmeasure/blob/main/src/joinmeasure/audit.py)
- [`joinmeasure.exceptions`](https://github.com/LeizhenZhang/joinmeasure/blob/main/src/joinmeasure/exceptions.py)
- [`joinmeasure.report`](https://github.com/LeizhenZhang/joinmeasure/blob/main/src/joinmeasure/report.py)
