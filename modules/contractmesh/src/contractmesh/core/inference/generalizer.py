"""Deterministic JSON-Schema generalization across a batch of traffic samples.

Uses genson (MIT-licensed) to merge a batch of concrete JSON payloads into a
single generalized JSON Schema, rather than hand-rolling recursive
object/array/type-union merging — see docs/adr/0003 for why.
"""

import hashlib
import json
from typing import Any

from genson import SchemaBuilder


def generalize(samples: list[dict[str, Any] | None]) -> dict:
    """Merge a batch of JSON-like payloads into one generalized JSON Schema.

    None entries (e.g. an empty request body) are skipped — genson only ever
    sees payloads that were actually present.
    """
    builder = SchemaBuilder()
    added_any = False
    for sample in samples:
        if sample is not None:
            builder.add_object(sample)
            added_any = True
    if not added_any:
        return {}
    schema = builder.to_schema()
    schema.pop("$schema", None)
    return schema


def generalize_endpoint(
    request_samples: list[dict[str, Any] | None], response_samples: list[dict[str, Any] | None]
) -> dict:
    return {
        "request": generalize(request_samples),
        "response": generalize(response_samples),
    }


def schema_hash(schema: dict) -> str:
    canonical = json.dumps(schema, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()
