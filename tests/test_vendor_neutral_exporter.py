from app.models import Trace
from app.observability.base import CompositeTraceExporter


class RecordingExporter:
    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled
        self.traces: list[Trace] = []

    def export(self, trace: Trace) -> bool:
        self.traces.append(trace)
        return True


def test_composite_exporter_fans_out_only_to_enabled_exporters() -> None:
    trace = Trace(application="demo", case_id="case-1", question="Question?")
    enabled = RecordingExporter(True)
    disabled = RecordingExporter(False)
    exporter = CompositeTraceExporter([enabled, disabled])

    assert exporter.enabled is True
    assert exporter.export(trace) is True
    assert enabled.traces == [trace]
    assert disabled.traces == []


def test_empty_composite_is_disabled_and_does_not_attempt_export() -> None:
    exporter = CompositeTraceExporter()
    assert exporter.enabled is False
    assert exporter.export(Trace(application="demo", case_id="case-1", question="Q")) is False
