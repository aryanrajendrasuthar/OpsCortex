import re
from typing import Any

# Order matters: credit card / SSN patterns are more specific and should run
# before the looser phone pattern to avoid a card number being mis-tagged as a phone number.
_PATTERNS: list[tuple[str, re.Pattern]] = [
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
    """Recursively scrub PII patterns out of string values in a JSON-like structure."""
    if isinstance(value, str):
        return scrub_text(value)
    if isinstance(value, dict):
        return {k: scrub_json(v) for k, v in value.items()}
    if isinstance(value, list):
        return [scrub_json(v) for v in value]
    return value
