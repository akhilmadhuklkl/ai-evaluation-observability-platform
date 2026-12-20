from typing import get_type_hints

from app.models import Trace
from app.observability.base import TraceExporter
from app.observability.langfuse import LangfuseExporter
from app.observability.phoenix import PhoenixExporter


def test_exporters_share_common_contract() -> None:
    trace = Trace(application="demo", case_id="case-1", question="Question?")
    for exporter in (PhoenixExporter(), LangfuseExporter()):
        assert isinstance(exporter.enabled, bool)
        assert exporter.export(trace) is False


def test_common_contract_has_trace_export_method() -> None:
    hints = get_type_hints(TraceExporter.export)
    assert hints["trace"] is Trace
    assert hints["return"] is bool
