# 1. Record architecture decisions

## Status
Accepted

## Context
`OpsCortex_Master_Project_Plan.md` at the repo root is the long-term product plan for all seven modules. It intentionally does not track the narrower, tactical decisions made while building each module's actual implementation — especially deliberate simplifications versus the plan, which need a documented rationale and upgrade path so future contributors (including future Claude Code sessions) don't mistake a scoping decision for an oversight.

## Decision
We use Architecture Decision Records (ADRs), one per significant decision, stored in `docs/adr/` and numbered sequentially. Each ADR follows: Status, Context, Decision, Consequences.

## Consequences
Any deviation from `OpsCortex_Master_Project_Plan.md` in an implemented module must be captured as an ADR before or alongside the code that implements it.
