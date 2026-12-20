"""Privacy redaction helpers for trace export boundaries."""

import re
from typing import Any

REDACTED = "[REDACTED]"
_PATTERNS = (
    re.compile(r"(?i)(api[_-]?key|password|passwd|token|secret)(\s*[:=]\s*)([^\s,;]+)"),
    re.compile(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b"),
    re.compile(r"(?<!\w)(?:\+?\d[\d ().-]{7,}\d)(?!\w)"),
    re.compile(r"(?i)\b(?:account|customer|user)[_-]?(?:id)?\s*[:=]\s*[A-Za-z0-9_-]+"),
    re.compile(r"(?i)\b(?:private|confidential|internal)[_-]?(?:document|doc|file)\b"),
)


def redact_text(value: str) -> str:
    result = _PATTERNS[0].sub(lambda match: f"{match.group(1)}{match.group(2)}{REDACTED}", value)
    for pattern in _PATTERNS[1:]:
        result = pattern.sub(REDACTED, result)
    return result


def redact_value(value: Any) -> Any:
    if isinstance(value, str):
        return redact_text(value)
    if isinstance(value, list):
        return [redact_value(item) for item in value]
    if isinstance(value, dict):
        return {key: redact_value(item) for key, item in value.items()}
    return value
