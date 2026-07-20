"""Optional Claude-based enrichment of already-classified schema changes.

This module can ONLY return human-readable explanation text keyed by
field_path. It never sees, computes, or is allowed to influence `severity` —
that decision is final by the time classify() (classifier.py) returns. If
ANTHROPIC_API_KEY is not configured, or any error occurs, this fails
gracefully by returning an empty mapping — the deterministic CI gate must
never depend on this module succeeding, or existing, at all.
"""

import logging

from contractmesh.core.inference.classifier import SchemaChange

logger = logging.getLogger(__name__)

_PROMPT_TEMPLATE = """\
You are annotating an API schema diff for a dashboard. For each change below,
write ONE short, plain-English sentence (under 25 words) explaining it to an
engineer. If a "field removed" and a "field added" look like the same field
was renamed (similar name or same type/position), say so explicitly in both
explanations. Respond as a JSON object mapping field_path -> explanation, and
nothing else.

Changes:
{changes}
"""


async def enrich_violations(changes: list[SchemaChange], *, api_key: str) -> dict[str, str]:
    if not api_key or not changes:
        return {}

    try:
        import json

        import anthropic

        client = anthropic.AsyncAnthropic(api_key=api_key)
        changes_json = json.dumps(
            [{"field_path": c.field_path, "description": c.description} for c in changes]
        )
        response = await client.messages.create(
            model="claude-3-5-haiku-latest",
            max_tokens=1024,
            messages=[{"role": "user", "content": _PROMPT_TEMPLATE.format(changes=changes_json)}],
        )
        text = response.content[0].text  # type: ignore[union-attr]
        explanations = json.loads(text)
        if not isinstance(explanations, dict):
            return {}
        return {k: str(v) for k, v in explanations.items()}
    except Exception:
        logger.warning("LLM enrichment failed; continuing without it", exc_info=True)
        return {}
