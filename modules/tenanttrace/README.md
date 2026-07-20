# TenantTrace

**Status: not implemented.** This is a placeholder for Module 2.

## Purpose

Attributes every infrastructure cost signal to the tenant that caused it, producing per-tenant gross margin in real time. Surfaces negative-margin customers, whale anomalies, and pricing floor recommendations.

Full specification: [`OpsCortex_Master_Project_Plan.md` §7](../../OpsCortex_Master_Project_Plan.md#7-module-2-tenanttrace).

## When this gets built

Follow the pattern established by [`modules/contractmesh`](../contractmesh/): a single Python/FastAPI service backed by PostgreSQL (TimescaleDB extension, per the plan's §7.2 hypertable schema) and Redis, not the full Kafka/Neo4j/Elasticsearch stack — see [ADR 0002](../../docs/adr/0002-single-stack-mvp-defer-kafka-neo4j-elasticsearch-java.md) for why, and re-evaluate that deferral only once a second module genuinely needs the shared graph.
