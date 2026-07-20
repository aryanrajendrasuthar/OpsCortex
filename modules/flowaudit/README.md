# FlowAudit

**Status: not implemented.** This is a placeholder for Module 4.

## Purpose

Detects when new code semantically contradicts established business rules by building a continuously updated index of domain logic across the entire codebase and checking every PR against it.

Full specification: [`OpsCortex_Master_Project_Plan.md` §9](../../OpsCortex_Master_Project_Plan.md#9-module-4-flowaudit).

## When this gets built

Follow the pattern established by [`modules/contractmesh`](../contractmesh/): a single Python/FastAPI service backed by PostgreSQL and Redis, not the full Kafka/Neo4j/Elasticsearch stack — see [ADR 0002](../../docs/adr/0002-single-stack-mvp-defer-kafka-neo4j-elasticsearch-java.md). FlowAudit shares SpecMind's need for rule/decision embeddings and should likely land after or alongside it, reusing whatever vector-search approach SpecMind establishes rather than introducing a second one.
