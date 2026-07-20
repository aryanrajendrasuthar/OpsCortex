# SpecMind

**Status: not implemented.** This is a placeholder for Module 3.

## Purpose

Builds a living semantic graph of all engineering decisions from Jira, Confluence, Slack, and GitHub. Detects when new code contradicts existing decisions. Generates structured technical specs from rough Jira tickets using prior decision context.

Full specification: [`OpsCortex_Master_Project_Plan.md` §8](../../OpsCortex_Master_Project_Plan.md#8-module-3-specmind).

## When this gets built

Follow the pattern established by [`modules/contractmesh`](../contractmesh/): a single Python/FastAPI service backed by PostgreSQL and Redis, not the full Kafka/Neo4j/Elasticsearch stack — see [ADR 0002](../../docs/adr/0002-single-stack-mvp-defer-kafka-neo4j-elasticsearch-java.md). SpecMind's semantic search needs (decision embeddings) are the strongest early candidate for reintroducing a vector-capable store (pgvector on the existing PostgreSQL instance is the natural first step, before a dedicated Elasticsearch cluster).
