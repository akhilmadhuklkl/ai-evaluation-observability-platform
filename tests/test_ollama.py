import pytest

from app.evaluation.ollama import OllamaJudgeProvider, OllamaProviderError


def test_ollama_provider_requests_json_and_parses_judgment() -> None:
    captured = {}

    def transport(path, payload):
        captured["path"] = path
        captured["payload"] = payload
        return {"response": '{"value": 0.8, "passed": true, "explanation": "good"}'}

    result = OllamaJudgeProvider(model="local-model", transport=transport)("Judge this")

    assert captured["path"] == "/api/generate"
    assert captured["payload"]["model"] == "local-model"
    assert captured["payload"]["format"] == "json"
    assert result["value"] == 0.8


def test_ollama_provider_rejects_malformed_response() -> None:
    def transport(path, payload):
        return {"response": "not json"}

    with pytest.raises(OllamaProviderError, match="valid judge JSON"):
        OllamaJudgeProvider(transport=transport)("Judge this")
