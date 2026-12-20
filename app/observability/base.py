"""Common contract for optional trace exporters."""

from typing import Protocol

from app.models import Trace


class TraceExporter(Protocol):
    """Minimal interface implemented by every external trace exporter."""

    enabled: bool

    def export(self, trace: Trace) -> bool:
        """Export a trace and report whether an export was attempted."""
        ...
