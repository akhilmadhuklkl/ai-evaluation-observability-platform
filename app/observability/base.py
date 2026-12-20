"""Common contract for optional trace exporters."""

from collections.abc import Iterable
from typing import Protocol

from app.models import Trace


class TraceExporter(Protocol):
    """Minimal interface implemented by every external trace exporter."""

    enabled: bool

    def export(self, trace: Trace) -> bool:
        """Export a trace and report whether an export was attempted."""
        ...


class CompositeTraceExporter:
    """Fan out traces to enabled exporters through the common contract."""

    def __init__(self, exporters: Iterable[TraceExporter] = ()) -> None:
        self.exporters = tuple(exporters)

    @property
    def enabled(self) -> bool:
        return any(exporter.enabled for exporter in self.exporters)

    def export(self, trace: Trace) -> bool:
        attempted = False
        for exporter in self.exporters:
            if exporter.enabled:
                exporter.export(trace)
                attempted = True
        return attempted


class TraceExportError(RuntimeError):
    """Raised after an exporter fails all configured attempts."""


class RetryingTraceExporter:
    """Add bounded retries to any exporter implementing TraceExporter."""

    def __init__(self, exporter: TraceExporter, *, max_attempts: int = 3) -> None:
        if max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        self.exporter = exporter
        self.max_attempts = max_attempts

    @property
    def enabled(self) -> bool:
        return self.exporter.enabled

    def export(self, trace: Trace) -> bool:
        if not self.enabled:
            return False
        last_error: Exception | None = None
        for _ in range(self.max_attempts):
            try:
                return self.exporter.export(trace)
            except Exception as exc:  # exporter boundaries must isolate vendor failures
                last_error = exc
        raise TraceExportError(
            f"trace export failed after {self.max_attempts} attempts"
        ) from last_error
