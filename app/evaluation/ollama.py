"""Optional local Ollama provider for LLM-as-a-judge evaluations."""

from collections.abc import Callable
from typing import Any

import httpx


class OllamaProviderError(RuntimeError):
    """Raised when the local Ollama service cannot provide a judgment."""


class OllamaJudgeProvider:
    """Call Ollama's local generate API and parse its JSON response."""

    def __init__(
        self,
        model: str = "qwen2.5:0.5b",
        endpoint: str = "http://localhost:11434",
        *,
        timeout_seconds: float = 60.0,
        transport: Callable[[str, dict[str, Any]], dict[str, Any]] | None = None,
    ) -> None:
        self.model = model
        self.endpoint = endpoint.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self._transport = transport

    def __call__(self, prompt: str) -> dict[str, Any]:
        payload = {"model": self.model, "prompt": prompt, "format": "json", "stream": False}
        try:
            if self._transport:
                response = self._transport("/api/generate", payload)
            else:
                result = httpx.post(
                    f"{self.endpoint}/api/generate",
                    json=payload,
                    timeout=self.timeout_seconds,
                )
                result.raise_for_status()
                response = result.json()
            generated = response["response"]
            if isinstance(generated, str):
                import json

                return json.loads(generated)
            if isinstance(generated, dict):
                return generated
        except (httpx.HTTPError, KeyError, TypeError, ValueError) as exc:
            raise OllamaProviderError("Ollama did not return valid judge JSON") from exc
        raise OllamaProviderError("Ollama did not return valid judge JSON")
