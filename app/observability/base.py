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
