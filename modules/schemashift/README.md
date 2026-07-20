# SchemaShift

**Status: not implemented.** This is a placeholder for Module 6.

## Purpose

An autonomous AI agent that plans, simulates, and executes database schema migrations with zero downtime. Monitors health in real time and rolls back automatically if latency or error rates spike beyond configured thresholds.

Full specification: [`OpsCortex_Master_Project_Plan.md` §11](../../OpsCortex_Master_Project_Plan.md#11-module-6-schemashift).

## When this gets built

Follow the pattern established by [`modules/contractmesh`](../contractmesh/): a single Python/FastAPI service backed by PostgreSQL and Redis, not the full Kafka/Neo4j/Elasticsearch stack — see [ADR 0002](../../docs/adr/0002-single-stack-mvp-defer-kafka-neo4j-elasticsearch-java.md). This module's natural cross-module link is ContractMesh (a detected schema change triggering a migration plan) — build that integration deliberately once both exist, rather than coupling them prematurely.
