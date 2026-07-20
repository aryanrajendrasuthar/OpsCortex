"""Lightweight, dependency-free PII scrubber run client-side before any sample
leaves the instrumented app. Deliberately duplicated (not imported) from the
server-side scrubber — this package must stay dependency-light (httpx only)
and must not import server-side code. The server re-scrubs on receipt as
defense in depth (see modules/contractmesh/src/contractmesh/core/pii.py)."""

import re
from typing import Any

_PATTERNS: list[tuple[str, "re.Pattern"]] = [
    ("EMAIL", re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")),
    ("CREDIT_CARD", re.compile(r"\b(?:\d[ -]*?){13,19}\b")),
    ("SSN", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("PHONE", re.compile(r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b")),
]


def scrub_text(value: str) -> str:
    for label, pattern in _PATTERNS:
        value = pattern.sub(f"[REDACTED_{label}]", value)
    return value


def scrub_json(value: Any) -> Any:
    if isinstance(value, str):
        return scrub_text(value)
    if isinstance(value, dict):
        return {k: scrub_json(v) for k, v in value.items()}
    if isinstance(value, list):
        return [scrub_json(v) for v in value]
    return value
