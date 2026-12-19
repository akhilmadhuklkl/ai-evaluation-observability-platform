from typing import Any

import pytest

from app.models import NormalizedAIResponse, Trace
from app.observability import LangfuseExporter, LangfuseExportError


def sample_trace() -> Trace:
    return Trace(
        application="demo",
        case_id="case-1",
        question="Refunds?",
        response=NormalizedAIResponse(answer="Five days."),
    )


def test_disabled_langfuse_exporter_does_not_send() -> None:
    called = False

    def transport(path: str, payload: dict[str, Any], headers: dict[str, str]) -> None:
        nonlocal called
        called = True

    assert LangfuseExporter(enabled=False, transport=transport).export(sample_trace()) is False
    assert called is False


def test_langfuse_exporter_sends_ingestion_batch() -> None:
    captured: dict[str, Any] = {}

    def transport(path: str, payload: dict[str, Any], headers: dict[str, str]) -> None:
        captured.update(path=path, payload=payload, headers=headers)

    assert (
        LangfuseExporter(
            enabled=True, public_key="pk", secret_key="sk", transport=transport
        ).export(sample_trace())
        is True
    )
    assert captured["path"] == "/api/public/ingestion"
    assert captured["payload"]["batch"][0]["type"] == "trace-create"
    assert captured["payload"]["batch"][0]["body"]["output"]["answer"] == "Five days."


def test_enabled_langfuse_requires_credentials() -> None:
    with pytest.raises(LangfuseExportError, match="keys are required"):
        LangfuseExporter(enabled=True).export(sample_trace())
