"""Linear preaggregation for left-side additive integer measures."""

from collections import Counter
from numbers import Integral

import pandas as pd

from .exceptions import JoinValidationError
from .report import JoinReport, MeasureSummary


def _key(value):
    if pd.api.types.is_scalar(value) and pd.isna(value):
        return None, "null"
    if isinstance(value, str):
        return str(value), "string"
    if isinstance(value, Integral) and not isinstance(value, bool):
        return int(value), "integer"
    raise JoinValidationError(
        "Only string and integer keys, with optional null keys, are supported"
    )


def audit_join(
    left: pd.DataFrame,
    right: pd.DataFrame,
    *,
    on: str,
    measures,
    how: str = "inner",
    null_keys: str = "match",
) -> JoinReport:
    """Predict per-key row and integer-measure effects without creating a join."""
    if not isinstance(left, pd.DataFrame) or not isinstance(right, pd.DataFrame):
        raise JoinValidationError("left and right must be pandas DataFrames")
    if not left.columns.is_unique or not right.columns.is_unique:
        raise JoinValidationError("DataFrames must not have duplicate column names")
    if not isinstance(on, str) or on not in left or on not in right:
        raise JoinValidationError("on must name one column present in both tables")
    if isinstance(measures, str):
        raise JoinValidationError("measures must be a sequence of integer column names")
    try:
        measures = list(measures)
    except TypeError as exc:
        raise JoinValidationError("measures must be a sequence") from exc
    if not measures or not all(isinstance(m, str) for m in measures):
        raise JoinValidationError("measures must be nonempty column names")
    if len(set(measures)) != len(measures) or on in measures:
        raise JoinValidationError("measures must be unique and separate from the key column")
    if any(m not in left for m in measures):
        raise JoinValidationError("A requested measure column is missing")
    if how not in {"inner", "left"} or null_keys not in {"match", "error"}:
        raise JoinValidationError("Supported options are how=inner/left and null_keys=match/error")
    if any(isinstance(frame[on].dtype, pd.CategoricalDtype) for frame in (left, right)):
        raise JoinValidationError("Categorical keys are outside this release's supported key types")

    kinds = set()
    counts = Counter()
    groups = {}
    for raw in right[on]:
        key, kind = _key(raw)
        if kind != "null":
            kinds.add(kind)
        elif null_keys == "error":
            raise JoinValidationError("Right table contains a null key")
        counts[key] += 1
    columns = [left[on]] + [left[name] for name in measures]
    for raw, *values in zip(*columns):
        key, kind = _key(raw)
        if kind != "null":
            kinds.add(kind)
        elif null_keys == "error":
            raise JoinValidationError("Left table contains a null key")
        integers = []
        for value in values:
            if not isinstance(value, Integral) or isinstance(value, bool):
                raise JoinValidationError(
                    "Measures must contain nonmissing integers; bool and coercion are unsupported"
                )
            integers.append(int(value))
        group = groups.setdefault(
            key,
            {"kind": kind, "rows": 0, "sum": [0] * len(measures), "absolute": [0] * len(measures)},
        )
        group["rows"] += 1
        for index, value in enumerate(integers):
            group["sum"][index] += value
            group["absolute"][index] += abs(value)
    if len(kinds) > 1:
        raise JoinValidationError("Mixed string and integer key types are unsupported")

    expected = extra = dropped = unmatched = 0
    totals = {
        name: {field: 0 for field in MeasureSummary.__dataclass_fields__} for name in measures
    }
    ordered = []
    for key_order, (key, group) in enumerate(groups.items()):
        matches = counts[key]
        multiplicity = max(1, matches) if how == "left" else matches
        row_count = group["rows"]
        expected += row_count * multiplicity
        extra += row_count * max(0, multiplicity - 1)
        dropped += row_count if multiplicity == 0 else 0
        unmatched += row_count if matches == 0 else 0
        for index, name in enumerate(measures):
            before = group["sum"][index]
            absolute = group["absolute"][index]
            values = {
                "before": before,
                "after": before * multiplicity,
                "net_delta": before * (multiplicity - 1),
                "duplicated_delta": before * max(0, multiplicity - 1),
                "dropped_delta": -before if multiplicity == 0 else 0,
                "duplicated_abs": absolute * max(0, multiplicity - 1),
                "dropped_abs": absolute if multiplicity == 0 else 0,
            }
            for field, value in values.items():
                totals[name][field] += value
            detail = {
                "key": key,
                "key_type": group["kind"],
                "measure": name,
                "left_rows": row_count,
                "right_matches": matches,
                "multiplicity": multiplicity,
                **values,
            }
            ordered.append(
                (-(values["duplicated_abs"] + values["dropped_abs"]), key_order, index, detail)
            )
    ordered.sort(key=lambda item: item[:3])
    return JoinReport(
        len(left),
        len(right),
        expected,
        extra,
        dropped,
        unmatched,
        {name: MeasureSummary(**values) for name, values in totals.items()},
        tuple(item[3] for item in ordered),
        how,
        null_keys,
    )
