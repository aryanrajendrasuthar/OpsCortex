# 3. Deterministic schema inference with optional LLM enrichment

## Status
Accepted

## Context
`OpsCortex_Master_Project_Plan.md` §6.2 describes the schema inferrer as calling an LLM directly on traffic batches to infer JSON Schema. ContractMesh's entire value proposition is gating CI/CD deploys — a non-deterministic classifier is a hard sell for a merge-blocking gate, and hard-requiring a paid LLM API key would mean the core product cannot function (or be tested) without one.

## Decision
Contract inference is deterministic JSON-Schema generalization (via `genson`) across a sliding window of samples per `(service, path_template, http_method)`: a field is required if present in every sample in the window; its type is the observed type union. The breaking-vs-additive classifier is a deterministic rule engine over two schema versions (see the rules in `modules/contractmesh/src/contractmesh/core/inference/classifier.py`).

An **optional** enrichment step runs only if `ANTHROPIC_API_KEY` is configured: it asks Claude for human-readable field descriptions and a plain-English hint when a violation looks like a field rename (removed + newly-added field with matching type/position). This step:
- Runs strictly *after* the classifier has already decided severity.
- Can only attach a `llm_explanation` string to a `Violation` — it cannot change `severity`.
- Fails gracefully (skip, log, continue) on any error, including a missing key.

This is enforced by a unit test that runs the same violation-producing scenario with and without an `ANTHROPIC_API_KEY` set and asserts identical `severity` values.

## Consequences
- The CI-gating path is fully deterministic, testable without network access or a paid API key, and cheap to run at scale.
- The "AI-powered" positioning from the plan is preserved honestly at the layer where it belongs — human-facing explanation — rather than claimed for the part of the system that most needs to be boring and reliable.
- Nested objects/arrays/type-unions are delegated to `genson` (MIT-licensed, permitted under the plan's §3.3 license policy) rather than hand-rolled, avoiding a common source of subtle MVP bugs.
