"""Quantify per-key duplication and loss before a pandas equality join."""

__version__ = "0.1.0"

from .audit import audit_join
from .exceptions import JoinPreservationError, JoinValidationError
from .report import JoinReport, MeasureSummary

__all__ = [
    "JoinPreservationError",
    "JoinReport",
    "JoinValidationError",
    "MeasureSummary",
    "audit_join",
]
