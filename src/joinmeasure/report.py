import json
from dataclasses import asdict, dataclass

import pandas as pd

from .exceptions import JoinPreservationError


@dataclass(frozen=True)
class MeasureSummary:
    before: int
    after: int
    net_delta: int
    duplicated_delta: int
    dropped_delta: int
    duplicated_abs: int
    dropped_abs: int


@dataclass(frozen=True)
class JoinReport:
    input_rows: int
    right_rows: int
    expected_rows: int
    extra_rows: int
    dropped_rows: int
    unmatched_left_rows: int
    measures: dict[str, MeasureSummary]
    details: tuple[dict, ...]
    how: str
    null_keys: str

    @property
    def preserved(self) -> bool:
        return self.extra_rows == 0 and self.dropped_rows == 0

    def assert_preserved(self) -> None:
        if not self.preserved:
            raise JoinPreservationError(str(self))

    def to_dict(self) -> dict:
        output = asdict(self)
        output["details"] = list(output["details"])
        output["preserved"] = self.preserved
        return output

    def to_json(self, **kwargs) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, allow_nan=False, **kwargs)

    def to_dataframe(self) -> pd.DataFrame:
        columns = [
            "key",
            "key_type",
            "measure",
            "left_rows",
            "right_matches",
            "multiplicity",
            "before",
            "after",
            "net_delta",
            "duplicated_delta",
            "dropped_delta",
            "duplicated_abs",
            "dropped_abs",
        ]
        frame = pd.DataFrame(self.details, columns=columns)
        frame["key"] = pd.Series([row["key"] for row in self.details], dtype=object)
        return frame

    def __str__(self) -> str:
        lines = [
            "Join Measure Audit",
            f"Rows {self.input_rows} -> {self.expected_rows}",
            f"Extra rows {self.extra_rows}; dropped rows {self.dropped_rows}",
        ]
        for name, summary in self.measures.items():
            lines += [
                f"Duplicated {name} {summary.duplicated_delta:+d}",
                f"Dropped {name} {summary.dropped_delta:+d}",
                f"Net difference {summary.net_delta:+d}",
            ]
        for row in self.details:
            state = (
                "missing"
                if row["multiplicity"] == 0
                else "duplicated"
                if row["multiplicity"] > 1
                else "preserved"
            )
            lines.append(f"{row['key']!r} {row['measure']} {state}")
        return "\n".join(lines)
