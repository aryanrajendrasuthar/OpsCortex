"""Enforces docs/adr/0003: the optional LLM enrichment layer must never be
able to influence classifier severity, and the deterministic gate must work
identically whether or not ANTHROPIC_API_KEY is configured.
"""

import pytest

from contractmesh.core.inference.classifier import classify
from contractmesh.core.inference.llm_enrichment import enrich_violations

_OLD_SCHEMA = {
    "request": {"type": "object", "properties": {}, "required": []},
    "response": {
        "type": "object",
        "properties": {"id": {"type": "string"}, "email": {"type": "string"}},
        "required": ["id", "email"],
    },
}
_NEW_SCHEMA = {
    "request": {"type": "object", "properties": {}, "required": []},
    "response": {
        "type": "object",
        "properties": {"id": {"type": "string"}},
        "required": ["id"],
    },
}


@pytest.mark.asyncio
async def test_enrichment_returns_empty_without_api_key():
    changes = classify(_OLD_SCHEMA, _NEW_SCHEMA)
    explanations = await enrich_violations(changes, api_key="")
    assert explanations == {}


@pytest.mark.asyncio
async def test_severity_is_identical_regardless_of_enrichment(monkeypatch):
    """The core assertion from ADR 0003: classify() alone determines severity —
    enrichment (or its absence) must never change it."""
    changes_without_key = classify(_OLD_SCHEMA, _NEW_SCHEMA)
    await enrich_violations(changes_without_key, api_key="")  # no-op, no key configured

    changes_with_key = classify(_OLD_SCHEMA, _NEW_SCHEMA)

    class _FakeMessages:
        async def create(self, **kwargs):
            class _Block:
                text = '{"response.email": "looks like a rename"}'

            class _Response:
                content = [_Block()]

            return _Response()

    class _FakeClient:
        def __init__(self, api_key):
            self.messages = _FakeMessages()

    monkeypatch.setattr("anthropic.AsyncAnthropic", _FakeClient)
    await enrich_violations(changes_with_key, api_key="sk-fake-key-for-test")

    severities_a = [(c.field_path, c.severity) for c in changes_without_key]
    severities_b = [(c.field_path, c.severity) for c in changes_with_key]
    assert severities_a == severities_b


@pytest.mark.asyncio
async def test_enrichment_fails_gracefully_on_error(monkeypatch):
    changes = classify(_OLD_SCHEMA, _NEW_SCHEMA)

    class _FailingClient:
        def __init__(self, api_key):
            raise RuntimeError("simulated network failure")

    monkeypatch.setattr("anthropic.AsyncAnthropic", _FailingClient)
    explanations = await enrich_violations(changes, api_key="sk-fake-key-for-test")
    assert explanations == {}
