class JoinValidationError(ValueError):
    """The requested audit is outside the supported input contract."""


class JoinPreservationError(AssertionError):
    """At least one left row would be counted zero or multiple times."""
