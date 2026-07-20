"""Deterministic breaking-change classifier.

Compares two generalized JSON Schemas (see generalizer.py) for the same endpoint
and produces a list of SchemaChange records. This module is intentionally free
of any LLM call — see docs/adr/0003 for why the CI-gating decision must be
fully deterministic. The optional LLM enrichment layer (llm_enrichment.py) may
only attach explanatory text to a change already classified here; it must never
be able to alter `severity`.

Direction matters for correctness:
- For a *response* schema (what the provider promises to produce), the
  provider breaks a consumer by producing MORE than before: a newly widened
  type union, a field that starts appearing (nothing to do since additive),
  a required field becoming optional (a consumer that assumed presence now
  gets nothing).
- For a *request* schema (what the provider accepts), the provider breaks a
  caller by accepting LESS than before: a narrowed type union, a field
  becoming required that previously was not.

Field removal is always breaking regardless of direction, on the conservative
assumption that a consumer may depend on any field that was ever present.
"""

from dataclasses import dataclass
from typing import Literal

Direction = Literal["request", "response"]
Severity = Literal["breaking", "additive"]


@dataclass(frozen=True)
class SchemaChange:
    field_path: str
    severity: Severity
    description: str


def _type_set(node: dict | None) -> set[str]:
    if not node:
        return set()
    t = node.get("type")
    if t is None:
        return set()
    return set(t) if isinstance(t, list) else {t}


def _diff_node(
    old_node: dict | None,
    new_node: dict | None,
    path: str,
    direction: Direction,
    strict_nullability: bool,
    out: list[SchemaChange],
) -> None:
    old_type = _type_set(old_node)
    new_type = _type_set(new_node)

    if "object" in old_type or "object" in new_type:
        old_props: dict = (old_node or {}).get("properties", {})
        new_props: dict = (new_node or {}).get("properties", {})
        old_required = set((old_node or {}).get("required", []))
        new_required = set((new_node or {}).get("required", []))

        for key in sorted(set(old_props) | set(new_props)):
            child_path = f"{path}.{key}" if path else key

            if key in old_props and key not in new_props:
                out.append(
                    SchemaChange(child_path, "breaking", f"Field '{child_path}' was removed")
                )
                continue

            if key not in old_props and key in new_props:
                added_required = key in new_required
                if direction == "request" and added_required:
                    out.append(
                        SchemaChange(
                            child_path,
                            "breaking",
                            f"New required field '{child_path}' added to request — "
                            "existing callers that omit it will now fail",
                        )
                    )
                else:
                    out.append(
                        SchemaChange(child_path, "additive", f"New field '{child_path}' added")
                    )
                continue

            was_required = key in old_required
            now_required = key in new_required
            if was_required != now_required:
                if now_required:
                    sev: Severity = "breaking" if direction == "request" else "additive"
                    out.append(
                        SchemaChange(
                            child_path,
                            sev,
                            f"Field '{child_path}' changed from optional to required",
                        )
                    )
                else:
                    sev = "breaking" if direction == "response" else "additive"
                    out.append(
                        SchemaChange(
                            child_path,
                            sev,
                            f"Field '{child_path}' changed from required to optional",
                        )
                    )

            _diff_node(
                old_props[key], new_props[key], child_path, direction, strict_nullability, out
            )

    if "array" in old_type or "array" in new_type:
        old_items = (old_node or {}).get("items")
        new_items = (new_node or {}).get("items")
        if old_items is not None or new_items is not None:
            _diff_node(old_items, new_items, f"{path}[]", direction, strict_nullability, out)

    ot, nt = set(old_type), set(new_type)
    if not strict_nullability:
        ot.discard("null")
        nt.discard("null")
    added, removed = nt - ot, ot - nt
    if direction == "response":
        if added:
            out.append(
                SchemaChange(
                    path,
                    "breaking",
                    f"Field '{path}' type widened: now may also be {sorted(added)}",
                )
            )
        if removed:
            out.append(
                SchemaChange(
                    path,
                    "additive",
                    f"Field '{path}' type narrowed (no longer {sorted(removed)}) — backward compatible",
                )
            )
    else:
        if removed:
            out.append(
                SchemaChange(
                    path,
                    "breaking",
                    f"Field '{path}' type narrowed: no longer accepts {sorted(removed)}",
                )
            )
        if added:
            out.append(
                SchemaChange(
                    path,
                    "additive",
                    f"Field '{path}' type widened (now also accepts {sorted(added)}) — backward compatible",
                )
            )


def classify(
    old_schema: dict | None, new_schema: dict, *, strict_nullability: bool = True
) -> list[SchemaChange]:
    """Diff a combined {"request": ..., "response": ...} schema pair.

    old_schema=None means this is the baseline version — nothing to violate yet.
    """
    if old_schema is None:
        return []

    changes: list[SchemaChange] = []
    for direction in ("request", "response"):
        _diff_node(
            old_schema.get(direction),
            new_schema.get(direction),
            direction,
            direction,  # type: ignore[arg-type]
            strict_nullability,
            changes,
        )
    return changes
