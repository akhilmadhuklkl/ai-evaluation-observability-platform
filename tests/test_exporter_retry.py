import pytest

from app.models import Trace
from app.observability.base import RetryingTraceExporter, TraceExportError


class FlakyExporter:
    enabled = True

    def __init__(self, failures: int) -> None:
        self.failures = failures
        self.attempts = 0

    def export(self, trace: Trace) -> bool:
        self.attempts += 1
        if self.attempts <= self.failures:
            raise ConnectionError("temporary exporter failure")
        return True


def test_retrying_exporter_succeeds_after_transient_failures() -> None:
    wrapped = FlakyExporter(failures=2)
    assert RetryingTraceExporter(wrapped, max_attempts=3).export(
        Trace(application="demo", case_id="one", question="Q")
    ) is True
    assert wrapped.attempts == 3


def test_retrying_exporter_raises_after_attempts_are_exhausted() -> None:
    wrapped = FlakyExporter(failures=3)
    with pytest.raises(TraceExportError, match="3 attempts"):
        RetryingTraceExporter(wrapped, max_attempts=3).export(
            Trace(application="demo", case_id="one", question="Q")
        )
    assert wrapped.attempts == 3


def test_retrying_exporter_rejects_invalid_attempt_count() -> None:
    with pytest.raises(ValueError, match="at least 1"):
        RetryingTraceExporter(FlakyExporter(0), max_attempts=0)
