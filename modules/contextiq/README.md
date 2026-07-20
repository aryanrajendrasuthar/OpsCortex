# ContextIQ

**Status: not implemented.** This is a placeholder for Module 7.

## Purpose

Provides token-level observability for LLM API usage across the platform. Identifies which tokens influenced responses (vs. which were ignored), optimizes prompts to reduce cost, enforces per-team token budgets, and traces context propagation in multi-agent chains.

Full specification: [`OpsCortex_Master_Project_Plan.md` §12](../../OpsCortex_Master_Project_Plan.md#12-module-7-contextiq).

## When this gets built

Follow the pattern established by [`modules/contractmesh`](../contractmesh/): a single Python/FastAPI service backed by PostgreSQL and Redis, not the full Kafka/Neo4j/Elasticsearch stack — see [ADR 0002](../../docs/adr/0002-single-stack-mvp-defer-kafka-neo4j-elasticsearch-java.md). ContextIQ is also the module most likely to reuse ContractMesh's optional-LLM-enrichment discipline from [ADR 0003](../../docs/adr/0003-deterministic-schema-inference-with-optional-llm-enrichment.md): budget enforcement and proxying must stay deterministic even though the module's insights layer is LLM-assisted.
