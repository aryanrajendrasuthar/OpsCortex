# PipelineGhost

**Status: not implemented.** This is a placeholder for Module 5.

## Purpose

Attaches to existing data pipeline orchestrators (Airflow, dbt, Prefect) and autonomously remediates known failure classes. For novel failures, generates structured root-cause reports and proposals instead of raw stack traces.

Full specification: [`OpsCortex_Master_Project_Plan.md` §10](../../OpsCortex_Master_Project_Plan.md#10-module-5-pipelineghost).

## When this gets built

Follow the pattern established by [`modules/contractmesh`](../contractmesh/): a single Python/FastAPI service backed by PostgreSQL and Redis, not the full Kafka/Neo4j/Elasticsearch stack — see [ADR 0002](../../docs/adr/0002-single-stack-mvp-defer-kafka-neo4j-elasticsearch-java.md). The plan's `RandomForestClassifier` failure classifier is a good early proof point that plain Scikit-learn (no separate ML infra) is enough at this scale.
