# OpsCortex — Master Project Plan

**Document version:** 1.0.0
**Effective date:** June 27, 2026
**Owner:** Aryan Suthar
**Classification:** Proprietary & Confidential

---

## Legal notice

Copyright © 2026 Aryan Suthar. All rights reserved.

OpsCortex, ContractMesh, FlowAudit, SpecMind, SchemaShift, PipelineGhost, TenantTrace, and ContextIQ are proprietary products of Aryan Suthar. No part of this document, codebase, architecture, or product specification may be reproduced, distributed, sublicensed, or used in any derivative work without the express written permission of the owner.

**Sole owner:** Aryan Suthar
**Contact:** aryanrajendrasuthar@gmail.com
**Portfolio:** portfolio-pi-three-93.vercel.app

---

## Table of contents

1. [Executive summary](#1-executive-summary)
2. [Platform overview](#2-platform-overview)
3. [Intellectual property and licensing](#3-intellectual-property-and-licensing)
4. [Repository and monorepo structure](#4-repository-and-monorepo-structure)
5. [Shared infrastructure — the intelligence graph](#5-shared-infrastructure)
6. [Module 1 — ContractMesh](#6-module-1-contractmesh)
7. [Module 2 — TenantTrace](#7-module-2-tenanttrace)
8. [Module 3 — SpecMind](#8-module-3-specmind)
9. [Module 4 — FlowAudit](#9-module-4-flowaudit)
10. [Module 5 — PipelineGhost](#10-module-5-pipelineghost)
11. [Module 6 — SchemaShift](#11-module-6-schemashift)
12. [Module 7 — ContextIQ](#12-module-7-contextiq)
13. [Security architecture](#13-security-architecture)
14. [DevOps and CI/CD](#14-devops-and-cicd)
15. [Observability and monitoring](#15-observability-and-monitoring)
16. [API documentation standards](#16-api-documentation-standards)
17. [Testing strategy](#17-testing-strategy)
18. [Phased delivery roadmap](#18-phased-delivery-roadmap)
19. [Pricing and go-to-market](#19-pricing-and-go-to-market)
20. [YC application checklist](#20-yc-application-checklist)

---

## 1. Executive summary

OpsCortex is an operational intelligence platform for engineering organizations. It connects seven AI-powered modules — API contract inference, business logic drift detection, decision knowledge graphs, self-healing data pipelines, per-tenant cost intelligence, autonomous database migrations, and LLM token observability — into a single shared intelligence graph.

The platform is architected so that each module provides immediate standalone value while compounding in power when combined. A breaking API change detected by ContractMesh can surface the SpecMind decision that explains why the field exists, the TenantTrace revenue at risk if consumers break, and the PipelineGhost pipelines that would fail downstream. No existing product provides this cross-domain intelligence.

**Target customer:** Engineering organizations with 15–200 engineers, $1M–$50M ARR, running microservices on AWS or Azure, using GitHub, Jira, and Confluence.

**Business model:** Bottom-up product-led growth. One module installed by one engineer creates team-wide value. PLG → enterprise motion.

**Pricing tiers:**
- Starter: Free (one module, limited usage)
- Team: $699/month (three modules)
- Platform: $1,999/month (all modules)
- Enterprise: Custom (SSO, on-prem, SLAs)

---

## 2. Platform overview

### 2.1 Product name and brand

| Item | Value |
|------|-------|
| Platform name | OpsCortex |
| Domain | opcortex.dev (primary), opcortex.io (redirect) |
| Tagline | The operational intelligence layer for engineering organizations |
| Logo mark | Cortex neural network mark — registered pending |

### 2.2 Module registry

| # | Module | Category | Primary buyer | Standalone value |
|---|--------|----------|---------------|-----------------|
| 1 | ContractMesh | API reliability | CTO / Platform eng | Deploy gate in 10 min |
| 2 | TenantTrace | Unit economics | CFO / CTO | Per-tenant cost in 48h |
| 3 | SpecMind | Knowledge mgmt | VP Engineering | Decision graph in 24h |
| 4 | FlowAudit | Code quality | Engineering manager | PR drift check live |
| 5 | PipelineGhost | Data reliability | Data engineering | Self-heal in week 1 |
| 6 | SchemaShift | DB operations | Backend engineering | Zero-downtime migration |
| 7 | ContextIQ | LLM governance | CTO / Finance | Token cost breakdown |

### 2.3 Core technology stack

**Backend:** Python 3.12 (FastAPI), Java 21 (Spring Boot 3), Node.js 22
**Frontend:** Next.js 14, TypeScript 5, Tailwind CSS
**Databases:** PostgreSQL 16 (TimescaleDB), Neo4j 5, Elasticsearch 8, Redis 7
**Messaging:** Apache Kafka 3.7
**Infrastructure:** Kubernetes 1.30, Docker, Terraform, Helm
**Cloud:** AWS primary (ECS/EKS, Lambda, S3, SQS, CloudWatch), Azure secondary (AKS, Service Bus)
**Observability:** OpenTelemetry, Prometheus, Grafana, Sentry
**AI/ML:** OpenAI GPT-4o, Anthropic Claude 3.5 Sonnet, Scikit-learn, PyTorch

---

## 3. Intellectual property and licensing

### 3.1 Proprietary license

All source code, architecture diagrams, product specifications, training data, model weights, documentation, and related intellectual property comprising the OpsCortex platform are the exclusive property of Aryan Suthar.

```
OpsCortex Proprietary License v1.0
Copyright (c) 2026 Aryan Suthar. All Rights Reserved.

NOTICE: All information contained herein is, and remains the property
of Aryan Suthar. The intellectual and technical concepts contained
herein are proprietary to Aryan Suthar and may be covered by U.S. and
foreign patents, patents in process, and are protected by trade secret
and copyright law.

Dissemination of this information or reproduction of this material is
strictly forbidden unless prior written permission is obtained from
Aryan Suthar at aryanrajendrasuthar@gmail.com.

Unauthorized copying, modification, distribution, public display,
or public performance of this proprietary work is strictly prohibited.
```

### 3.2 Per-module copyright registry

| Module | Copyright year | Registration status |
|--------|---------------|---------------------|
| OpsCortex platform (core) | 2026 | Owner: Aryan Suthar |
| ContractMesh | 2026 | Owner: Aryan Suthar |
| TenantTrace | 2026 | Owner: Aryan Suthar |
| SpecMind | 2026 | Owner: Aryan Suthar |
| FlowAudit | 2026 | Owner: Aryan Suthar |
| PipelineGhost | 2026 | Owner: Aryan Suthar |
| SchemaShift | 2026 | Owner: Aryan Suthar |
| ContextIQ | 2026 | Owner: Aryan Suthar |

### 3.3 Third-party license compliance

All third-party dependencies must be audited at onboarding and on every dependency update. Prohibited license types: GPL v2, GPL v3, AGPL (any version), SSPL. Permitted: MIT, Apache 2.0, BSD 2-Clause, BSD 3-Clause, ISC, MPL 2.0 (file-level). All permitted third-party licenses are acknowledged in `/THIRD_PARTY_NOTICES.md` at the root of each module repository.

### 3.4 Trade secret protection

The following constitute trade secrets protected under the Defend Trade Secrets Act (DTSA) and applicable state law:

- The shared intelligence graph schema (node types, edge definitions, query patterns)
- The LLM prompt library for rule extraction, schema inference, and drift detection
- The change classifier rule engine decision tree
- The contract inference sampling algorithm and statistical model
- The cost attribution tag resolver chain architecture
- All customer data, usage patterns, and derived analytics

---

## 4. Repository and monorepo structure

### 4.1 Monorepo layout

```
opcortex/
├── .github/
│   ├── workflows/
│   │   ├── ci.yml                  # Per-module CI on PR
│   │   ├── cd-staging.yml          # Deploy to staging on main merge
│   │   ├── cd-production.yml       # Deploy to production on release tag
│   │   ├── security-scan.yml       # Nightly Snyk + TruffleHog + CodeQL
│   │   └── dependency-audit.yml    # Weekly npm audit + pip-audit
│   ├── CODEOWNERS                  # Aryan Suthar owns all paths
│   ├── pull_request_template.md
│   └── SECURITY.md
│
├── apps/
│   ├── dashboard/                  # Next.js 14 unified web dashboard
│   ├── docs/                       # Next.js docs site (docs.opcortex.dev)
│   └── landing/                    # Marketing landing page
│
├── packages/
│   ├── shared-graph/               # Neo4j + Elasticsearch shared layer
│   ├── shared-auth/                # JWT + OAuth2 + RBAC shared library
│   ├── shared-kafka/               # Kafka producer/consumer abstractions
│   ├── shared-types/               # TypeScript type definitions
│   ├── shared-ui/                  # React component library
│   └── shared-config/              # ESLint, Prettier, Tailwind config
│
├── modules/
│   ├── contractmesh/               # Module 1
│   │   ├── services/
│   │   │   ├── traffic-tap/        # Python: HTTP middleware + Kafka publisher
│   │   │   ├── schema-inferrer/    # Python: LLM schema inference worker
│   │   │   ├── contract-registry/  # Java/Spring Boot: REST API + storage
│   │   │   └── deploy-validator/   # Python: FastAPI validation endpoint
│   │   ├── plugins/
│   │   │   ├── github-action/      # GitHub Actions composite action
│   │   │   ├── jenkins-plugin/     # Groovy Jenkins plugin
│   │   │   └── envoy-filter/       # Lua Envoy sidecar filter
│   │   ├── docs/
│   │   ├── tests/
│   │   └── helm/
│   │
│   ├── tenanttrace/                # Module 2
│   ├── specmind/                   # Module 3
│   ├── flowaudit/                  # Module 4
│   ├── pipelineghost/              # Module 5
│   ├── schemashift/                # Module 6
│   └── contextiq/                  # Module 7
│
├── infrastructure/
│   ├── terraform/
│   │   ├── aws/                    # VPC, EKS, RDS, ElastiCache, MSK
│   │   ├── azure/                  # AKS, Service Bus (secondary)
│   │   └── modules/                # Reusable Terraform modules
│   ├── helm/
│   │   ├── opcortex-platform/      # Umbrella Helm chart
│   │   └── values/
│   │       ├── staging.yaml
│   │       └── production.yaml
│   └── k8s/
│       ├── namespaces/
│       ├── network-policies/
│       └── rbac/
│
├── scripts/
│   ├── bootstrap.sh                # Local dev environment setup
│   ├── seed-graph.py               # Seed Neo4j with test data
│   └── generate-api-docs.sh        # OpenAPI spec generation
│
├── .env.example                    # Environment variable template (no secrets)
├── .gitignore
├── .gitleaks.toml                  # Secret detection config
├── LICENSE                         # Proprietary license
├── THIRD_PARTY_NOTICES.md
├── SECURITY.md
├── CONTRIBUTING.md                 # Internal contribution guidelines
├── CHANGELOG.md
├── docker-compose.yml              # Local dev stack
├── docker-compose.test.yml         # Integration test stack
├── turbo.json                      # Turborepo pipeline config
└── package.json                    # Workspace root
```

### 4.2 Branch strategy

| Branch | Purpose | Protection rules |
|--------|---------|-----------------|
| `main` | Production-ready code | Require PR, 1 approval (owner), all CI green, no force push |
| `staging` | Pre-production integration | Require PR, CI green |
| `develop` | Active development integration | CI green required |
| `feature/*` | New features | No restrictions |
| `fix/*` | Bug fixes | No restrictions |
| `release/v*` | Release candidates | Owner approval required |

### 4.3 Commit message standard

```
<type>(<scope>): <subject>

<body>

<footer>

Types: feat | fix | docs | style | refactor | perf | test | chore | security
Scope: contractmesh | tenanttrace | specmind | flowaudit | pipelineghost | schemashift | contextiq | shared | infra | docs
```

---

## 5. Shared infrastructure

### 5.1 Intelligence graph schema

The shared graph is the platform's core architectural advantage. All seven modules write to and read from a unified Neo4j + Elasticsearch store, enabling cross-module intelligence that no individual tool can produce.

#### Neo4j node types

| Node label | Primary module | Key properties |
|-----------|---------------|----------------|
| `Service` | ContractMesh | name, repo_url, language, team |
| `ApiContract` | ContractMesh | version, schema_json, inferred_at, sample_count |
| `BusinessRule` | FlowAudit | rule_text, domain, file_path, line_number |
| `Decision` | SpecMind | decision_text, domain, author, created_at, staleness_score |
| `Tenant` | TenantTrace | tenant_id, arr_monthly, plan, region |
| `PipelineRun` | PipelineGhost | dag_id, task_id, failure_type, resolution |
| `Migration` | SchemaShift | migration_id, table_name, strategy, status |
| `LlmRequest` | ContextIQ | request_id, model, prompt_tokens, completion_tokens, cost_usd |
| `SourceDocument` | SpecMind | source_type, source_url, content_hash, ingested_at |
| `Organisation` | Platform | org_id, name, plan_tier, created_at |
| `User` | Platform | user_id, email, role, last_active |

#### Neo4j relationship types

| Relationship | From → To | Description |
|-------------|-----------|-------------|
| `EXPOSES` | Service → ApiContract | Service has this contract |
| `CONSUMES` | Service → ApiContract | Service depends on this contract |
| `IMPLEMENTS` | Service → Decision | Code implements this decision |
| `CONTRADICTS` | BusinessRule → Decision | Rule conflicts with decision |
| `SUPERSEDES` | Decision → Decision | Newer decision replaces older |
| `AFFECTS` | Decision → Service | Decision governs this service |
| `COSTS` | Service → Tenant | Service usage attributed to tenant |
| `TRIGGERED` | PipelineRun → Service | Failure caused by schema change |
| `MIGRATES` | Migration → ApiContract | Migration will change contract |
| `EXPLAINS` | Decision → BusinessRule | Decision is the rationale for rule |
| `BELONGS_TO` | User → Organisation | User is member of org |
| `OWNS` | Organisation → Service | Org owns this service |

#### Elasticsearch indices

| Index | Shard count | Fields | Purpose |
|-------|------------|--------|---------|
| `decisions` | 2 | decision_text (text + knn_dense_vector 1536d), domain, author | SpecMind + FlowAudit semantic search |
| `business_rules` | 2 | rule_text (text + knn_dense_vector 1536d), domain, file_path | FlowAudit rule matching |
| `contracts` | 2 | schema_json, service_pair, version | ContractMesh contract lookup |
| `pipeline_failures` | 1 | exception_type, dag_id, log_excerpt | PipelineGhost pattern matching |
| `audit_log` | 3 | action, actor, resource, timestamp | Compliance and security audit |

### 5.2 Shared authentication architecture

All modules share a single authentication layer. Every API request is authenticated and authorized before reaching module business logic.

**Authentication flow:**
1. Client obtains JWT via `/auth/token` (OAuth2 client credentials or user login)
2. JWT contains: `org_id`, `user_id`, `roles[]`, `module_permissions{}`, `exp`
3. All module APIs validate JWT signature using shared RSA-256 public key
4. RBAC middleware checks `module_permissions` before handler execution
5. All authentication events written to `audit_log` Elasticsearch index

**Roles:**

| Role | Permissions |
|------|-------------|
| `owner` | All operations, billing, user management, API key management |
| `admin` | All operations except billing |
| `engineer` | Read all data, trigger validations, mark items reviewed |
| `viewer` | Read-only access to dashboards and reports |
| `api_key` | Scoped machine-to-machine access (CI/CD integrations) |

### 5.3 Environment configuration

All secrets managed via AWS Secrets Manager (production) and `.env` files (local only, never committed). Environment variables prefixed by module:

```bash
# Platform
OPCORTEX_ENV=production
OPCORTEX_JWT_SECRET_ARN=arn:aws:secretsmanager:...
OPCORTEX_ENCRYPTION_KEY_ARN=arn:aws:secretsmanager:...

# Database
POSTGRES_URL=postgresql://...
NEO4J_URL=bolt://...
ELASTICSEARCH_URL=https://...
REDIS_URL=redis://...

# Kafka
KAFKA_BROKERS=broker1:9092,broker2:9092
KAFKA_SASL_USERNAME=...
KAFKA_SASL_PASSWORD_ARN=arn:aws:secretsmanager:...

# Module-specific (example: ContractMesh)
CONTRACTMESH_SAMPLE_RATE=0.1
CONTRACTMESH_PII_SCRUB_ENABLED=true
CONTRACTMESH_INFERENCE_BATCH_SIZE=100
```

---

## 6. Module 1 — ContractMesh

### 6.1 Purpose

Passively infers API contracts from real inter-service traffic and blocks any deploy that would break a downstream consumer. Zero manual contract files required.

### 6.2 Technical specification

**Services:**

| Service | Language | Framework | Port | Responsibility |
|---------|----------|-----------|------|---------------|
| `traffic-tap` | Python 3.12 | FastAPI | 8001 | HTTP middleware SDK + Kafka publisher |
| `schema-inferrer` | Python 3.12 | Celery worker | — | LLM schema inference from traffic batches |
| `contract-registry` | Java 21 | Spring Boot | 8002 | REST API, contract storage, versioning |
| `deploy-validator` | Python 3.12 | FastAPI | 8003 | Validation endpoint for CI/CD gates |

**Kafka topics:**

| Topic | Partitions | Retention | Purpose |
|-------|-----------|-----------|---------|
| `contractmesh.traffic.{consumer}.{provider}` | 6 | 24h | Raw traffic samples |
| `contractmesh.contracts.updated` | 3 | 7d | Contract version events |
| `contractmesh.violations.detected` | 3 | 30d | Breaking change events |

**Data flow:**
1. Traffic tap middleware samples 1-in-10 requests
2. PII scrubber strips email, phone, SSN, credit card patterns
3. Sampled payload published to `contractmesh.traffic.*` topic
4. Schema inferrer consumes in 100-sample batches, calls LLM
5. Inferred JSON Schema stored in contract registry
6. On deploy: validator queries registry for consumer contracts
7. Change classifier (rule engine + LLM) determines breaking vs additive
8. CI/CD gate passes or fails based on classifier output

### 6.3 API endpoints

```
POST   /api/v1/validate                  Validate a pending deploy
GET    /api/v1/contracts                 List all contracts for org
GET    /api/v1/contracts/{id}            Get contract detail
GET    /api/v1/contracts/{id}/versions   Contract version history
GET    /api/v1/services                  List discovered services
GET    /api/v1/services/{id}/consumers   List consumer contracts
GET    /api/v1/violations                List breaking change history
POST   /api/v1/violations/{id}/resolve   Mark violation resolved
GET    /api/v1/health                    Health check
```

### 6.4 Plugin specifications

**GitHub Actions (`contractmesh/validate-contracts@v1`):**
```yaml
- uses: opcortex/contractmesh-action@v1
  with:
    service-name: order-service
    version: ${{ github.sha }}
    api-key: ${{ secrets.OPCORTEX_API_KEY }}
    fail-on-breaking: true
    slack-notify: true
```

**Python middleware (`pip install opcortex-contractmesh`):**
```python
from opcortex.contractmesh import ContractMeshMiddleware
app.add_middleware(ContractMeshMiddleware, api_key="...", service_name="my-service")
```

**Java Spring Boot (`@EnableContractMesh`):**
```java
@SpringBootApplication
@EnableContractMesh(serviceName = "order-service")
public class Application {}
```

### 6.5 Documentation structure

```
modules/contractmesh/docs/
├── README.md               # Quick start (10-minute install)
├── architecture.md         # System design and data flow
├── api-reference.md        # OpenAPI 3.1 spec (auto-generated)
├── github-action.md        # GitHub Actions integration guide
├── jenkins-plugin.md       # Jenkins integration guide
├── envoy-sidecar.md        # Kubernetes Envoy filter guide
├── python-middleware.md    # Python SDK reference
├── java-spring-boot.md     # Spring Boot integration reference
├── configuration.md        # All configuration options
├── security.md             # PII scrubbing and data handling
├── troubleshooting.md      # Common issues and fixes
└── changelog.md            # Version history
```

---

## 7. Module 2 — TenantTrace

### 7.1 Purpose

Attributes every infrastructure cost signal to the tenant that caused it, producing per-tenant gross margin in real time. Surfaces negative-margin customers, whale anomalies, and pricing floor recommendations.

### 7.2 Technical specification

**Services:**

| Service | Language | Framework | Port | Responsibility |
|---------|----------|-----------|------|---------------|
| `cost-ingester` | Python 3.12 | FastAPI + Celery | 8011 | AWS Cost Explorer + CloudWatch adapter |
| `tag-resolver` | Python 3.12 | FastAPI | 8012 | Tenant ID attribution engine |
| `cost-allocator` | Python 3.12 | Celery worker | — | Shared cost apportionment |
| `anomaly-detector` | Python 3.12 | Celery + Scikit-learn | — | Whale detection + MoM spike alerts |
| `margin-api` | Java 21 | Spring Boot | 8013 | REST API, GraphQL, margin calculations |

**TimescaleDB hypertable schema:**
```sql
CREATE TABLE tenant_costs (
  time          TIMESTAMPTZ NOT NULL,
  org_id        UUID NOT NULL,
  tenant_id     TEXT NOT NULL,
  service       TEXT NOT NULL,
  cost_usd      NUMERIC(12,6) NOT NULL,
  attribution   JSONB,         -- {method, confidence, weight}
  source        TEXT NOT NULL  -- 'aws_direct' | 'apportionment' | 'llm_api'
);
SELECT create_hypertable('tenant_costs', 'time');

CREATE TABLE tenant_metadata (
  org_id        UUID NOT NULL,
  tenant_id     TEXT NOT NULL,
  arr_monthly   NUMERIC(12,2),
  plan          TEXT,
  contract_start DATE,
  PRIMARY KEY (org_id, tenant_id)
);
```

**Tag resolver plugin system:**
- `HttpHeaderResolver` — reads `X-Tenant-ID` or custom header
- `JwtClaimResolver` — extracts `tenant_id` from JWT sub-claims
- `DatabasePrefixResolver` — maps DB table prefix to tenant
- `AwsResourceTagResolver` — reads AWS resource tags
- `KafkaHeaderResolver` — reads Kafka message header
- `FallbackApportionmentResolver` — statistical apportionment for shared resources

### 7.3 API endpoints

```
GET    /api/v1/tenants                     List all tenants with costs
GET    /api/v1/tenants/{id}                Per-tenant cost breakdown
GET    /api/v1/tenants/{id}/margin         Margin history and projection
GET    /api/v1/insights/whales             Tenants above cost threshold
GET    /api/v1/insights/negative-margin    All negative-margin tenants
GET    /api/v1/insights/anomalies          MoM spike anomalies
GET    /api/v1/pricing/floor/{id}          Minimum price for target margin
POST   /api/v1/tenants/{id}/arr            Update ARR for tenant
GET    /api/v1/reports/board               Board-ready summary export
GET    /api/v1/export/csv                  Full CSV export
```

### 7.4 Documentation structure

```
modules/tenanttrace/docs/
├── README.md
├── architecture.md
├── api-reference.md
├── tag-resolver-guide.md   # How to configure the tag resolver chain
├── aws-setup.md            # AWS IAM permissions required
├── apportionment-models.md # How shared costs are attributed
├── anomaly-detection.md    # How whale and spike alerts work
├── security.md             # Data privacy and tenant isolation
├── troubleshooting.md
└── changelog.md
```

---

## 8. Module 3 — SpecMind

### 8.1 Purpose

Builds a living semantic graph of all engineering decisions from Jira, Confluence, Slack, and GitHub. Detects when new code contradicts existing decisions. Generates structured technical specs from rough Jira tickets using prior decision context.

### 8.2 Technical specification

**Services:**

| Service | Language | Framework | Port | Responsibility |
|---------|----------|-----------|------|---------------|
| `doc-ingester` | Python 3.12 | FastAPI + Celery | 8021 | Confluence, Jira, Slack, Linear connectors |
| `decision-extractor` | Python 3.12 | Celery worker | — | LLM extraction of decision nodes |
| `embedder` | Python 3.12 | Celery worker | — | OpenAI embeddings + Elasticsearch indexing |
| `drift-detector` | Python 3.12 | FastAPI | 8022 | PR diff analysis + contradiction detection |
| `spec-generator` | Python 3.12 | FastAPI | 8023 | Ticket → spec generation |
| `graph-api` | Java 21 | Spring Boot | 8024 | Neo4j REST + GraphQL API |

**Decision extraction prompt (system):**
```
You are a senior technical analyst. Extract every business or engineering 
decision from the provided document as structured JSON. A decision is a 
deliberate, lasting choice with domain impact — not a task, status update, 
or meeting note. Return an array of decision objects:

{
  "decision_text": "Precise statement of the decision made",
  "domain": "billing|auth|pricing|data|api|security|infrastructure|other",
  "entities_affected": ["service names", "concepts", "modules"],
  "preconditions": ["conditions under which this decision applies"],
  "exceptions": ["known exceptions or edge cases"],
  "confidence": 0.0-1.0,
  "author_hint": "person who made the decision if mentioned"
}

Return only the JSON array. Return an empty array if no decisions are found.
```

**Staleness scoring:**
```python
def compute_staleness_score(decision: Decision) -> float:
    age_days = (now() - decision.created_at).days
    code_change_recency = days_since_last_related_code_change(decision)
    domain_activity_rate = domain_pr_rate_last_90d(decision.domain)
    
    age_factor = min(age_days / 180, 1.0)  # max score at 6 months
    activity_factor = domain_activity_rate / 10  # normalized
    
    return round((age_factor * 0.6) + (activity_factor * 0.4), 2)
```

### 8.3 API endpoints

```
GET    /api/v1/decisions                  Search decision graph
GET    /api/v1/decisions/{id}             Decision detail with lineage
POST   /api/v1/decisions                  Create manual decision node
PUT    /api/v1/decisions/{id}             Update decision
GET    /api/v1/decisions/{id}/history     Version history + supersedes chain
GET    /api/v1/spec/generate              Generate spec from Jira ticket
GET    /api/v1/drift/check                Check PR diff for contradictions
GET    /api/v1/staleness                  List stale decisions requiring review
POST   /api/v1/sources/connect            Connect new data source
GET    /api/v1/graph/module/{name}        All decisions affecting a module
```

### 8.4 Documentation structure

```
modules/specmind/docs/
├── README.md
├── architecture.md
├── api-reference.md
├── connectors/
│   ├── confluence.md
│   ├── jira.md
│   ├── slack.md
│   ├── linear.md
│   └── notion.md
├── decision-extraction.md  # How LLM extraction works + tuning
├── drift-detection.md      # PR drift detection configuration
├── spec-generator.md       # Spec generation usage
├── staleness-scoring.md    # How staleness is computed
├── vscode-extension.md     # VS Code extension guide
├── slack-bot.md            # /specmind slash command guide
├── security.md
├── troubleshooting.md
└── changelog.md
```

---

## 9. Module 4 — FlowAudit

### 9.1 Purpose

Detects when new code semantically contradicts established business rules by building a continuously updated index of domain logic across the entire codebase and checking every PR against it.

### 9.2 Technical specification

**Services:**

| Service | Language | Framework | Port | Responsibility |
|---------|----------|-----------|------|---------------|
| `code-crawler` | Python 3.12 | FastAPI + Celery | 8031 | Repo indexing, AST parsing, rule extraction |
| `rule-embedder` | Python 3.12 | Celery worker | — | Rule embedding + Elasticsearch indexing |
| `pr-analyzer` | Python 3.12 | FastAPI | 8032 | PR webhook + diff analysis |
| `conflict-reporter` | Python 3.12 | FastAPI | 8033 | GitHub comment formatter + merge gate |

**Supported languages (AST parsers):**

| Language | Parser | Rule extraction quality |
|----------|--------|------------------------|
| Python | tree-sitter-python | High |
| Java | tree-sitter-java | High |
| TypeScript | tree-sitter-typescript | High |
| JavaScript | tree-sitter-javascript | Medium |
| Go | tree-sitter-go | Medium |
| C# | tree-sitter-c-sharp | Medium |

**Conflict detection pipeline:**
1. PR opened → webhook received
2. Diff parsed → changed hunks extracted with file path + line numbers
3. Each hunk embedded → kNN search against rule index (threshold 0.78)
4. Top-5 candidates sent to LLM judge:
   ```
   Does the new code in hunk A logically contradict business rule B?
   Consider: logical negation, ordering violations, scope conflicts, 
   eligibility conflicts. Answer JSON:
   {
     "contradicts": boolean,
     "severity": "high|medium|low",
     "explanation": "plain English explanation under 100 words",
     "fix_suggestion": "one-sentence fix recommendation"
   }
   ```
5. High severity → merge block + PR comment
6. Medium → PR comment, no block
7. Low → optional dashboard alert only

**False positive management:**
- Thumbs up/down feedback per conflict card
- Domain-specific threshold tuning (security: 0.85, billing: 0.80, other: 0.78)
- Weekly precision report to dashboard
- Target: < 12% false positive rate at 4 weeks post-install

### 9.3 API endpoints

```
POST   /api/v1/index/repo              Trigger full repo index
GET    /api/v1/rules                   Search business rule index
GET    /api/v1/rules/{id}              Rule detail with code link
GET    /api/v1/conflicts               List detected conflicts
GET    /api/v1/conflicts/{id}          Conflict detail
POST   /api/v1/conflicts/{id}/resolve  Mark conflict reviewed
POST   /api/v1/feedback                Submit false positive feedback
GET    /api/v1/precision               Precision/recall metrics
```

### 9.4 Documentation structure

```
modules/flowaudit/docs/
├── README.md
├── architecture.md
├── api-reference.md
├── rule-extraction.md       # How rules are extracted from code
├── conflict-detection.md    # Detection algorithm and thresholds
├── false-positive-tuning.md # How to tune per-domain thresholds
├── github-app.md            # GitHub App setup and configuration
├── language-support.md      # Supported languages and limitations
├── vscode-extension.md
├── security.md
├── troubleshooting.md
└── changelog.md
```

---

## 10. Module 5 — PipelineGhost

### 10.1 Purpose

Attaches to existing data pipeline orchestrators (Airflow, dbt, Prefect) and autonomously remediates known failure classes. For novel failures, generates structured root-cause reports and proposals instead of raw stack traces.

### 10.2 Technical specification

**Services:**

| Service | Language | Framework | Port | Responsibility |
|---------|----------|-----------|------|---------------|
| `failure-receiver` | Python 3.12 | FastAPI | 8041 | Webhook listener for orchestrators |
| `pattern-classifier` | Python 3.12 | Celery + Scikit-learn | — | ML failure classification |
| `remediation-engine` | Python 3.12 | Celery worker | — | Apply fix recipes, trigger re-runs |
| `llm-analyst` | Python 3.12 | Celery worker | — | Root-cause analysis for novel failures |
| `notification-service` | Python 3.12 | FastAPI | 8042 | Slack + PagerDuty integration |

**Failure taxonomy and remediation matrix:**

| Failure class | Detection pattern | Auto-remediation | Escalate if |
|--------------|------------------|-----------------|-------------|
| Schema drift | `ColumnNotFound`, `DataTypeMismatch` | Patch mapping, re-run | Patch confidence < 0.8 |
| Null violation | `IntegrityError`, `NullValueException` | Apply configured policy (coerce/filter/default) | Policy not configured |
| API timeout | `ConnectionError`, `TimeoutError` | Exponential retry (max 8 attempts, base 30s) | All retries exhausted |
| Resource exhaustion | `MemoryError`, `DiskFullException` | Reduce batch by 50%, retry | Reduction > 3 times |
| Volume anomaly | Row count outside P5–P95 window | Quarantine run, alert | Always alert |
| Novel failure | No pattern match | LLM root-cause report | Always escalate |

**ML classifier:**
- Algorithm: Scikit-learn `RandomForestClassifier` (100 estimators)
- Features: exception_class, log_keywords (TF-IDF), dag_id, task_id, hour_of_day
- Training: bootstrapped from 500 synthetic + 50 real labelled failures
- Retraining: weekly batch on accumulated resolved failures
- Fallback: regex rule engine if classifier confidence < 0.7

**PagerDuty auto-resolve:**
```python
async def auto_resolve_pagerduty(incident_key: str, resolution: str):
    await pagerduty_client.post("/v2/enqueue", json={
        "routing_key": PAGERDUTY_INTEGRATION_KEY,
        "event_action": "resolve",
        "dedup_key": incident_key,
        "payload": {
            "summary": f"Auto-resolved by PipelineGhost: {resolution}",
            "source": "opcortex-pipelineghost"
        }
    })
```

### 10.3 Orchestrator integration

**Airflow (Python callback):**
```python
from opcortex.pipelineghost import PipelineGhostCallback
default_args = {
    "on_failure_callback": PipelineGhostCallback(api_key="...", dag_id="{{ dag.dag_id }}")
}
```

**dbt Cloud (native webhook):**
Configure `https://api.opcortex.dev/modules/pipelineghost/webhook/dbt` as a dbt Cloud notification webhook. No additional configuration required.

**Prefect (flow decorator):**
```python
from opcortex.pipelineghost import ghost_monitor
@ghost_monitor(api_key="...")
@flow
def my_pipeline(): ...
```

### 10.4 Documentation structure

```
modules/pipelineghost/docs/
├── README.md
├── architecture.md
├── api-reference.md
├── orchestrators/
│   ├── airflow.md
│   ├── dbt-cloud.md
│   ├── prefect.md
│   └── dagster.md
├── failure-taxonomy.md      # Failure classes and remediation
├── ml-classifier.md         # How the classifier works
├── fix-recipes.md           # Fix recipe library management
├── pagerduty-integration.md
├── slack-notifications.md
├── security.md
├── troubleshooting.md
└── changelog.md
```

---

## 11. Module 6 — SchemaShift

### 11.1 Purpose

An autonomous AI agent that plans, simulates, and executes database schema migrations with zero downtime. Monitors health in real time and rolls back automatically if latency or error rates spike beyond configured thresholds.

### 11.2 Technical specification

**Services:**

| Service | Language | Framework | Port | Responsibility |
|---------|----------|-----------|------|---------------|
| `workload-analyzer` | Python 3.12 | FastAPI | 8051 | Query log analysis + schema inspection |
| `migration-planner` | Python 3.12 | FastAPI | 8052 | LLM migration strategy generation |
| `shadow-runner` | Python 3.12 | Celery worker | — | Cloned schema dry-run execution |
| `live-executor` | Python 3.12 | Celery worker | — | Batched live migration with health check |
| `rollback-controller` | Python 3.12 | FastAPI | 8053 | Signal-triggered automated rollback |

**Supported databases:**

| Database | Adapter | Zero-downtime technique |
|----------|---------|------------------------|
| PostgreSQL 13+ | `asyncpg` | Shadow table + batched copy + atomic rename |
| MySQL 8+ | `aiomysql` | `pt-online-schema-change` integration |
| MongoDB 6+ | `motor` | Dual-write + migration worker + cutover |

**LLM migration planning prompt:**
```
Given the current schema, query workload analysis, and requested change:
Generate 2-3 migration strategies ranked by risk level.

For each strategy provide:
{
  "strategy_name": "descriptive name",
  "risk_level": "low|medium|high",
  "risk_factors": ["list of risks"],
  "estimated_duration_minutes": integer,
  "requires_maintenance_window": boolean,
  "steps": ["ordered list of migration steps"],
  "rollback_steps": ["ordered rollback procedure"],
  "recommended_monitoring": ["metrics to watch during migration"]
}

Rank strategies from lowest to highest risk.
```

**Health monitor thresholds (configurable per migration):**
```yaml
health_monitor:
  check_interval_seconds: 2
  p95_latency_spike_pct: 20      # Rollback if p95 increases > 20%
  error_rate_spike_pct: 5        # Rollback if error rate increases > 5%
  lock_wait_threshold_ms: 500    # Alert if lock waits exceed 500ms
  monitoring_window_minutes: 10  # Monitor this long post-migration
  auto_rollback: true
```

**Audit trail (PostgreSQL):**
```sql
CREATE TABLE schemashift_migrations (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id          UUID NOT NULL,
  database_alias  TEXT NOT NULL,
  target_table    TEXT NOT NULL,
  change_desc     TEXT NOT NULL,
  strategy_chosen TEXT NOT NULL,
  status          TEXT NOT NULL,  -- planned|running|completed|rolled_back|failed
  started_at      TIMESTAMPTZ,
  completed_at    TIMESTAMPTZ,
  rows_affected   BIGINT,
  p95_before_ms   NUMERIC(8,2),
  p95_after_ms    NUMERIC(8,2),
  rollback_reason TEXT,
  created_by      UUID NOT NULL,
  created_at      TIMESTAMPTZ DEFAULT now()
);
```

### 11.3 CLI reference

```bash
# Install
pip install opcortex-schemashift

# Plan a migration (no execution)
schemashift plan --db postgresql://... --change "add index on orders(customer_id)"

# Dry run on shadow schema
schemashift dry-run --db postgresql://... --strategy "shadow_table" --plan-id abc123

# Execute live migration
schemashift execute --db postgresql://... --plan-id abc123 --confirm

# Monitor an in-progress migration
schemashift monitor --migration-id abc123

# Roll back manually
schemashift rollback --migration-id abc123

# View migration history
schemashift history --db postgresql://...
```

### 11.4 Documentation structure

```
modules/schemashift/docs/
├── README.md
├── architecture.md
├── api-reference.md
├── cli-reference.md           # Full CLI documentation
├── databases/
│   ├── postgresql.md
│   ├── mysql.md
│   └── mongodb.md
├── migration-strategies.md    # Shadow table, pt-osc, dual-write
├── health-monitoring.md       # Thresholds and rollback triggers
├── audit-trail.md             # Compliance audit log
├── github-integration.md      # PR-triggered migration planning
├── security.md
├── troubleshooting.md
└── changelog.md
```

---

## 12. Module 7 — ContextIQ

### 12.1 Purpose

Provides token-level observability for LLM API usage across the platform. Identifies which tokens influenced responses (vs. which were ignored), optimizes prompts to reduce cost, enforces per-team token budgets, and traces context propagation in multi-agent chains.

### 12.2 Technical specification

**Services:**

| Service | Language | Framework | Port | Responsibility |
|---------|----------|-----------|------|---------------|
| `proxy` | Python 3.12 | FastAPI | 8061 | Drop-in LLM API proxy, request/response intercept |
| `token-profiler` | Python 3.12 | Celery worker | — | Attention sampling + token attribution |
| `context-optimizer` | Python 3.12 | Celery worker | — | Prompt compression via small model |
| `budget-governor` | Python 3.12 | FastAPI | 8062 | Real-time budget enforcement + alerts |
| `chain-tracer` | Python 3.12 | FastAPI | 8063 | Multi-agent token propagation tracing |

**Supported LLM providers:**
- OpenAI (GPT-4o, GPT-4o mini, GPT-3.5 Turbo)
- Anthropic (Claude 3.5 Sonnet, Claude 3 Haiku, Claude 3 Opus)
- Azure OpenAI Service
- Google Gemini (1.5 Pro, 1.5 Flash)
- AWS Bedrock (Claude, Llama, Mistral)

**SDK usage (Python):**
```python
from opcortex.contextiq import ContextIQClient

# Drop-in replacement for openai.OpenAI()
client = ContextIQClient(
    provider="openai",
    api_key=os.getenv("OPENAI_API_KEY"),
    opcortex_api_key=os.getenv("OPCORTEX_API_KEY"),
    feature_tag="customer-support-bot",
    team_tag="platform-eng"
)
# Use exactly as you would the native client
response = client.chat.completions.create(...)
```

**Budget governance rules:**
```yaml
budgets:
  - name: marketing-chatbot
    team: marketing
    daily_token_limit: 2_000_000
    monthly_usd_limit: 500
    alert_at_pct: 80
    enforce_at_pct: 100
    slack_channel: "#marketing-alerts"
    escalation_email: cto@company.com
```

### 12.3 API endpoints

```
GET    /api/v1/usage/summary           Token usage summary by period
GET    /api/v1/usage/by-feature        Usage breakdown by feature tag
GET    /api/v1/usage/by-team           Usage breakdown by team
GET    /api/v1/cost/breakdown          Cost breakdown by provider + model
GET    /api/v1/budgets                 List budget rules
POST   /api/v1/budgets                 Create budget rule
GET    /api/v1/budgets/{id}/status     Current budget consumption
GET    /api/v1/chains/{id}             Agent chain trace detail
GET    /api/v1/optimization/report     Prompt optimization recommendations
```

### 12.4 Documentation structure

```
modules/contextiq/docs/
├── README.md
├── architecture.md
├── api-reference.md
├── sdk/
│   ├── python.md
│   ├── node.md
│   └── java.md
├── providers/
│   ├── openai.md
│   ├── anthropic.md
│   ├── azure-openai.md
│   ├── gemini.md
│   └── aws-bedrock.md
├── budget-governance.md   # Budget rules and enforcement
├── token-profiler.md      # How token attribution works
├── chain-tracing.md       # Multi-agent trace documentation
├── security.md            # Data handling, PII in prompts
├── troubleshooting.md
└── changelog.md
```

---

## 13. Security architecture

### 13.1 Security principles

OpsCortex is designed to meet the security requirements of enterprise engineering organizations handling sensitive code, business logic, and financial data. The following principles govern all security decisions:

1. **Zero trust** — no implicit trust between services or components
2. **Least privilege** — every service, user, and API key has minimum necessary permissions
3. **Defense in depth** — multiple independent security controls at every layer
4. **Encryption everywhere** — all data encrypted at rest and in transit
5. **Audit everything** — all access, mutations, and authentications logged immutably

### 13.2 Authentication and authorization

| Control | Implementation |
|---------|---------------|
| User authentication | OAuth2 with PKCE (GitHub, Google SSO) + email/password (Argon2id) |
| Machine auth | API keys (256-bit, SHA-256 hashed in DB, shown once at creation) |
| Token format | JWT RS256, 15-minute access tokens, 7-day refresh tokens |
| MFA | TOTP (RFC 6238) enforced for all admin and owner roles |
| Session storage | HttpOnly + Secure + SameSite=Strict cookies; OS keychain for CLI |
| RBAC | Role-based access control enforced at API middleware, not business logic |
| IDOR prevention | All resource queries scoped to `org_id` extracted from JWT |

### 13.3 Data security

| Control | Implementation |
|---------|---------------|
| Data in transit | TLS 1.3 minimum; HSTS with 1-year max-age; TLS 1.2 disabled |
| Data at rest | AES-256-GCM for all sensitive fields; AWS KMS for key management |
| PII handling | Regex + NER-based PII scrubber runs before any data persistence |
| Database | Supabase RLS / PostgreSQL row-level security on all tables; parameterized queries only |
| Secret management | AWS Secrets Manager (production); no hardcoded secrets; git-secrets pre-commit hook |
| Sensitive field encryption | AES-256-GCM applied to: API keys, tenant metadata, connection strings |

### 13.4 Application security

| Control | Implementation |
|---------|---------------|
| Input validation | Zod (TypeScript) + Pydantic (Python) on all API endpoints |
| SQL injection | Parameterized queries only; ORM query builders; no raw SQL interpolation |
| XSS prevention | DOMPurify on all HTML rendering; CSP headers |
| CSRF | SameSite=Strict cookies; CSRF token on all state-changing forms |
| Rate limiting | `rate-limiter-flexible` (Redis-backed); 100 req/15min on auth endpoints |
| CORS | Exact origin whitelist; no wildcard origins in production |
| Security headers | `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy: geolocation=()`, `Content-Security-Policy` |
| Dependency scanning | npm audit + pip-audit + Snyk on every PR; Dependabot on all repos |

### 13.5 Infrastructure security

| Control | Implementation |
|---------|---------------|
| Network | VPC with private subnets for all databases and internal services; NAT gateway for egress |
| Kubernetes | Network policies restricting pod-to-pod communication; RBAC on all service accounts |
| Container security | Non-root containers; read-only root filesystems; no `--privileged` flag |
| Secrets in K8s | External Secrets Operator pulling from AWS Secrets Manager; no K8s Secrets with plain values |
| Image scanning | Trivy on all container images in CI; block images with critical CVEs |
| Node security | IMDSv2 required on all EC2 instances; instance metadata service restricted |

### 13.6 CI/CD security gates

Every PR must pass all of the following before merge is allowed:

```yaml
security_gates:
  - npm audit --audit-level=high        # No high or critical npm vulnerabilities
  - pip-audit --severity high           # No high or critical Python vulnerabilities  
  - trufflehog git --only-verified      # No verified secrets in commit history
  - gitleaks detect --source .          # No secrets in current files
  - codeql analyze                      # SAST: SQL injection, XSS, path traversal
  - snyk test --severity-threshold=high # Snyk SCA scan
  - trivy image --exit-code 1 --severity CRITICAL  # No critical container CVEs
```

### 13.7 Log retention and compliance

| Log type | Retention | Storage | Access |
|---------|-----------|---------|--------|
| Security events (auth, RBAC) | 2 years | S3 Glacier | Owner only |
| API access logs | 90 days | CloudWatch | Admin+ |
| Application errors | 30 days | Sentry | Engineer+ |
| Audit trail (mutations) | 3 years | PostgreSQL + S3 | Admin+ |
| Infrastructure logs | 30 days | CloudWatch | Admin+ |

**Never log:** passwords, API keys, JWT tokens, PII, raw SQL with values, LLM prompt contents.

### 13.8 Vulnerability disclosure policy

Security vulnerabilities should be reported to `security@opcortex.dev`. All reports acknowledged within 48 hours. Critical vulnerabilities patched within 72 hours of confirmed reproduction. A `SECURITY.md` file at repository root documents this policy and the PGP key for encrypted disclosure.

---

## 14. DevOps and CI/CD

### 14.1 Environment matrix

| Environment | Branch | Trigger | Purpose |
|------------|--------|---------|---------|
| Local dev | any | Manual | Development and unit testing |
| Preview | `feature/*` | PR opened | Integration testing, PR review |
| Staging | `main` | Push to main | Full integration, load testing |
| Production | `release/v*` | Git tag | Live customer traffic |

### 14.2 CI pipeline (per module, GitHub Actions)

```yaml
name: CI

on: [push, pull_request]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Lint Python
        run: ruff check . && mypy .
      - name: Lint TypeScript
        run: pnpm eslint . && pnpm tsc --noEmit

  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: timescale/timescaledb:latest-pg16
      redis:
        image: redis:7-alpine
    steps:
      - name: Unit tests
        run: pytest tests/unit --cov --cov-fail-under=80
      - name: Integration tests
        run: pytest tests/integration

  security:
    runs-on: ubuntu-latest
    steps:
      - name: Secret scan
        run: trufflehog git --only-verified .
      - name: SAST
        uses: github/codeql-action/analyze@v3
      - name: Dependency audit
        run: pip-audit --severity high && npm audit --audit-level=high

  build:
    runs-on: ubuntu-latest
    needs: [lint, test, security]
    steps:
      - name: Build Docker image
        run: docker build -t opcortex/$MODULE:${{ github.sha }} .
      - name: Scan image
        run: trivy image --exit-code 1 --severity CRITICAL opcortex/$MODULE:${{ github.sha }}
      - name: Push to ECR
        run: aws ecr push opcortex/$MODULE:${{ github.sha }}
```

### 14.3 CD pipeline (staging and production)

Deployments use GitOps via ArgoCD. Helm chart values are updated with the new image tag on successful CI. ArgoCD detects the change and applies it to the cluster.

```
staging:  auto-sync, no approval required
production: manual sync gate — owner approval required via ArgoCD UI
```

**Rollback procedure:**
```bash
# Immediate rollback to previous release
argocd app rollback opcortex-production

# Or via Helm
helm rollback opcortex-platform -n opcortex
```

### 14.4 Infrastructure as code

All cloud infrastructure managed via Terraform with remote state in S3 + DynamoDB locking. No manual console changes permitted in staging or production. All changes go through `terraform plan` review in PR before `terraform apply` in CD.

```
infrastructure/terraform/aws/
├── main.tf          # Provider configuration
├── vpc.tf           # VPC, subnets, NAT gateways, security groups
├── eks.tf           # EKS cluster, node groups, IRSA roles
├── rds.tf           # PostgreSQL RDS Multi-AZ instances
├── elasticache.tf   # Redis ElastiCache cluster
├── msk.tf           # Managed Streaming for Kafka
├── opensearch.tf    # OpenSearch (Elasticsearch-compatible) domain
├── s3.tf            # Storage buckets with versioning + encryption
├── iam.tf           # IAM roles and policies
├── secrets.tf       # Secrets Manager resources (no values)
└── outputs.tf       # Exported values for other modules
```

---

## 15. Observability and monitoring

### 15.1 Metrics (Prometheus + Grafana)

Every service exposes a `/metrics` endpoint scraped by Prometheus. Standard metrics collected for all services:

| Metric | Type | Labels |
|--------|------|--------|
| `opcortex_http_requests_total` | Counter | module, endpoint, method, status_code |
| `opcortex_http_request_duration_seconds` | Histogram | module, endpoint |
| `opcortex_background_jobs_total` | Counter | module, job_type, status |
| `opcortex_background_job_duration_seconds` | Histogram | module, job_type |
| `opcortex_kafka_messages_consumed_total` | Counter | module, topic |
| `opcortex_kafka_consumer_lag` | Gauge | module, topic, partition |
| `opcortex_llm_tokens_total` | Counter | module, provider, model |
| `opcortex_llm_cost_usd_total` | Counter | module, provider, model |

**Grafana dashboards (one per module + one platform-wide):**
- Platform overview: request rates, error rates, P95 latency per module
- ContractMesh: contracts inferred, violations detected, deploy blocks
- TenantTrace: tenants tracked, anomalies detected, negative margin count
- SpecMind: decisions indexed, drift detections, spec generations
- FlowAudit: rules indexed, conflicts detected, false positive rate
- PipelineGhost: failures received, auto-heals, escalations, MTTR
- SchemaShift: migrations planned, executed, rolled back, P95 before/after
- ContextIQ: tokens processed, cost tracked, budgets enforced

### 15.2 Distributed tracing (OpenTelemetry)

All services instrumented with OpenTelemetry SDK. Traces exported to Jaeger (development) and AWS X-Ray (production). Every cross-service call carries `traceparent` header. Sampling rate: 1% in production, 100% for error traces.

### 15.3 Error tracking (Sentry)

All unhandled exceptions captured in Sentry with:
- Full stack trace
- Request context (headers, body hash — no PII)
- User context (user_id, org_id — no email in prod)
- Module and service tags
- Release version tag

Sentry alert routing: P1 (critical) → PagerDuty → owner phone. P2 (high) → Slack `#ops-alerts`. P3 (medium) → daily digest email.

### 15.4 Alerting thresholds

| Alert | Threshold | Severity | Channel |
|-------|-----------|----------|---------|
| API error rate | > 1% over 5 min | P1 | PagerDuty |
| P95 API latency | > 2000ms over 5 min | P2 | Slack |
| Kafka consumer lag | > 10,000 messages | P2 | Slack |
| LLM API cost spike | > 200% of rolling average | P2 | Slack |
| Failed health check | Any pod unhealthy > 2 min | P1 | PagerDuty |
| Certificate expiry | < 14 days remaining | P2 | Slack |
| Disk usage | > 80% | P2 | Slack |

---

## 16. API documentation standards

### 16.1 OpenAPI specification

Every module's REST API is fully documented in OpenAPI 3.1 YAML format. Specs are auto-generated from code annotations and published to `docs.opcortex.dev/api/{module}`. All endpoints include:

- Summary and description
- Request body schema with examples
- All response schemas (200, 400, 401, 403, 404, 429, 500)
- Authentication requirements
- Rate limit documentation in headers

### 16.2 API versioning policy

All APIs versioned at the URL path level (`/api/v1/`, `/api/v2/`). Breaking changes require a new major version. Prior major version supported for 12 months after new version release. Deprecation notices published minimum 90 days before removal.

### 16.3 Rate limits

| Plan | Requests per minute | Burst | Concurrent connections |
|------|--------------------|----|----------------------|
| Free | 30 | 60 | 2 |
| Team | 300 | 600 | 10 |
| Platform | 1,000 | 2,000 | 30 |
| Enterprise | Custom | Custom | Custom |

Rate limit headers returned on all responses:
```
X-RateLimit-Limit: 300
X-RateLimit-Remaining: 247
X-RateLimit-Reset: 1719532800
Retry-After: 12  (only on 429)
```

### 16.4 Changelog and versioning

CHANGELOG.md maintained at root of each module following Keep a Changelog format. Semantic versioning (SemVer 2.0.0) for all released packages. Git tags follow `v{MAJOR}.{MINOR}.{PATCH}`.

---

## 17. Testing strategy

### 17.1 Test pyramid

| Level | Coverage target | Framework | Run on |
|-------|----------------|-----------|--------|
| Unit tests | ≥ 80% line coverage | pytest (Python), JUnit 5 (Java), Vitest (TS) | Every commit |
| Integration tests | Critical paths | pytest + testcontainers | Every PR |
| Contract tests | All inter-service APIs | Pact | Every PR |
| E2E tests | Happy paths per module | Playwright | Staging deploy |
| Load tests | P95 latency SLOs | k6 | Weekly on staging |
| Security tests | OWASP Top 10 | OWASP ZAP | Weekly on staging |

### 17.2 Test data management

- Unit tests: factories and fixtures, no real external services
- Integration tests: Docker Compose stack with seeded test data
- Staging: anonymized copy of production-like data, refreshed weekly
- No production data ever used in tests

### 17.3 Performance SLOs

| Endpoint category | P50 | P95 | P99 |
|------------------|-----|-----|-----|
| API read | < 50ms | < 200ms | < 500ms |
| API write | < 100ms | < 500ms | < 1000ms |
| Contract validation | < 500ms | < 2000ms | < 3000ms |
| Spec generation | < 2000ms | < 6000ms | < 10000ms |
| Schema inference job | < 30s | < 120s | < 300s |

---

## 18. Phased delivery roadmap

### Phase 0 — Foundation (Weeks 1–3)

**Goal:** Shared infrastructure before any module code is written.

- [ ] Monorepo scaffolded with Turborepo
- [ ] Shared graph schema finalized (Neo4j node types, Elasticsearch indices)
- [ ] Shared auth library (JWT + RBAC) implemented and tested
- [ ] Shared Kafka library (producer/consumer abstractions) implemented
- [ ] PostgreSQL schema migrations framework configured (Alembic + Flyway)
- [ ] Docker Compose local dev stack operational (all databases + Kafka)
- [ ] CI/CD pipeline operational for monorepo
- [ ] Security baseline: TruffleHog, CodeQL, Dependabot configured
- [ ] Terraform infrastructure: VPC, EKS cluster, RDS, ElastiCache, MSK
- [ ] Domain registered, SSL certificates issued
- [ ] `aryanrajendrasuthar@gmail.com` copyright registration initiated

**Deliverable:** Empty platform shell that any module can plug into.

---

### Phase 1 — ContractMesh (Weeks 4–10)

**Goal:** First module, first paying customer, first deploy blocked.

- [ ] Python HTTP middleware (FastAPI + Flask + Django support)
- [ ] Java Spring Boot filter
- [ ] Kafka ingestion pipeline + PII scrubber
- [ ] LLM schema inferrer (100-sample batch processing)
- [ ] Contract registry REST API (Spring Boot)
- [ ] Change classifier (rule engine + LLM judge)
- [ ] GitHub Actions composite action (`contractmesh/validate-contracts@v1`)
- [ ] Deploy validator FastAPI endpoint
- [ ] Slack deploy block notifications
- [ ] ContractMesh web dashboard (Next.js, basic contract list + health)
- [ ] Full test suite (unit + integration + contract tests)
- [ ] Complete documentation (`modules/contractmesh/docs/`)
- [ ] PyPI package published (`opcortex-contractmesh`)
- [ ] GitHub Marketplace listing published
- [ ] First design partner onboarded
- [ ] First deploy blocked in production by ContractMesh

**Success metric:** 1 paying customer, 1 deploy blocked. MRR: $499.

---

### Phase 2 — TenantTrace (Weeks 11–17)

**Goal:** Second module, second buyer persona (CFO), cross-module link.

- [ ] AWS Cost Explorer adapter (boto3)
- [ ] CloudWatch metrics ingestion
- [ ] Tag resolver plugin system (all 6 resolver types)
- [ ] Shared cost apportioner (configurable models)
- [ ] TimescaleDB hypertable schema + Alembic migrations
- [ ] Scikit-learn anomaly detector (IsolationForest)
- [ ] Margin calculator + pricing floor API
- [ ] Slack weekly digest bot
- [ ] TenantTrace web dashboard (tenant table + anomaly alerts)
- [ ] GraphQL API layer (Strawberry)
- [ ] Cross-module link: TenantTrace costs → shared graph Tenant nodes
- [ ] Complete documentation
- [ ] 2–3 design partner onboardings
- [ ] ContractMesh → TenantTrace link: deploy block shows revenue at risk

**Success metric:** 3 paying customers. MRR: $2,000+.

---

### Phase 3 — SpecMind (Weeks 18–24)

**Goal:** Third module, first cross-module intelligence story, YC-ready.

- [ ] Confluence + Jira OAuth connectors
- [ ] Slack Events API connector
- [ ] Decision extractor (LLM pipeline)
- [ ] OpenAI embedder + Elasticsearch indexing
- [ ] Staleness scorer
- [ ] Drift detector (PR webhook + LLM judge)
- [ ] Spec generator API
- [ ] GitHub App (PR comments, merge gate)
- [ ] Knowledge explorer (Next.js, search + graph view)
- [ ] VS Code extension (sidebar + inline warnings)
- [ ] Slack bot (`/specmind why`)
- [ ] Cross-module story: ContractMesh breaking change → SpecMind decision surfaced
- [ ] Complete documentation
- [ ] YC W27 application submitted
- [ ] Demo video recorded (all 3 modules)

**Success metric:** YC application submitted. 5+ paying customers. MRR: $5,000+.

---

### Phase 4 — FlowAudit (Weeks 25–31)

**Goal:** Fourth module, SpecMind + FlowAudit compound value demonstrated.

- [ ] tree-sitter multi-language AST parser (Python, Java, TypeScript, Go)
- [ ] Business rule extractor (LLM pipeline)
- [ ] Rule embedder + Elasticsearch indexing
- [ ] PR analyzer (webhook + diff parser)
- [ ] Conflict detection (vector similarity + LLM judge)
- [ ] GitHub PR comment formatter + merge block
- [ ] False positive feedback loop + domain threshold tuning
- [ ] FlowAudit dashboard (conflict list + precision metrics)
- [ ] VS Code extension enhancement (FlowAudit inline warnings)
- [ ] Cross-module link: FlowAudit rule → SpecMind decision (`EXPLAINS` edge)
- [ ] Complete documentation

**Success metric:** 12+ paying customers. MRR: $10,000+.

---

### Phase 5 — PipelineGhost (Weeks 32–38)

**Goal:** Fifth module, first automated cross-module resolution (TenantTrace → PipelineGhost).

- [ ] Airflow callback plugin
- [ ] dbt Cloud webhook adapter
- [ ] Prefect flow decorator
- [ ] Log ingestion + structured parser
- [ ] Scikit-learn failure classifier (RandomForestClassifier)
- [ ] Remediation engine (6 failure classes)
- [ ] LLM root-cause analyst
- [ ] Fix recipe library store (PostgreSQL)
- [ ] PagerDuty auto-resolve integration
- [ ] Slack incident bot
- [ ] PipelineGhost dashboard (heal rate, MTTR, recipe library)
- [ ] Cross-module: TenantTrace whale alert → PipelineGhost pipeline load context
- [ ] Complete documentation
- [ ] PyPI packages: `opcortex-pipelineghost-airflow`, `opcortex-pipelineghost-dbt`

**Success metric:** 20+ paying customers. MRR: $20,000+.

---

### Phase 6 — SchemaShift (Weeks 39–45)

**Goal:** Sixth module. First ContractMesh → SchemaShift automated pipeline.

- [ ] Workload analyzer (pg_stat_statements, slow query log)
- [ ] LLM migration planner (2-3 strategy generation)
- [ ] Shadow schema runner (clone + dry-run)
- [ ] Live executor (batched writes, lock management)
- [ ] Health monitor (2-second sampling, configurable thresholds)
- [ ] Rollback controller (signal-triggered auto-revert)
- [ ] Audit trail PostgreSQL schema
- [ ] CLI (`pip install opcortex-schemashift`)
- [ ] GitHub integration (PR-triggered migration planning)
- [ ] SchemaShift dashboard (migration history, risk heatmap)
- [ ] Cross-module: ContractMesh detects schema change → SchemaShift plans migration
- [ ] Complete documentation

**Success metric:** 30+ paying customers. MRR: $35,000+.

---

### Phase 7 — ContextIQ + Enterprise (Weeks 46–52)

**Goal:** Seventh module, enterprise tier launched, Series A narrative complete.

- [ ] Drop-in LLM proxy (all 5 providers)
- [ ] Token profiler (attention sampling)
- [ ] Context optimizer (compression via small model)
- [ ] Budget governor (real-time enforcement)
- [ ] Agent chain tracer (OpenTelemetry-style spans)
- [ ] ContextIQ dashboard (cost by feature, waste heatmap, chain traces)
- [ ] Python + Node.js + Java SDKs
- [ ] Cross-module: TenantTrace LLM cost → ContextIQ token breakdown
- [ ] Enterprise tier: SSO (SAML 2.0), audit log export, on-prem Helm chart
- [ ] SOC 2 Type I audit initiated
- [ ] Complete documentation
- [ ] Series A materials prepared

**Success metric:** 50+ paying customers. MRR: $50,000+. Series A raise initiated.

---

## 19. Pricing and go-to-market

### 19.1 Pricing tiers

| Feature | Free | Team ($699/mo) | Platform ($1,999/mo) | Enterprise |
|---------|------|----------------|---------------------|-----------|
| Modules | 1 (limited) | Any 3 | All 7 | All 7 |
| API requests/min | 30 | 300 | 1,000 | Custom |
| Org members | 3 | 15 | Unlimited | Unlimited |
| Data retention | 7 days | 90 days | 1 year | Custom |
| Slack integration | — | Yes | Yes | Yes |
| GitHub App | 1 repo | Unlimited | Unlimited | Unlimited |
| SSO | — | — | — | SAML 2.0 |
| On-prem deploy | — | — | — | Yes |
| SLA | None | 99.5% | 99.9% | 99.95% |
| Support | Community | Email (48h) | Email (24h) | Dedicated (4h) |

### 19.2 Distribution channels

1. GitHub Marketplace (ContractMesh GitHub Action — primary PLG motion)
2. PyPI packages (all Python middleware and CLI tools)
3. Direct website (opcortex.dev)
4. Product Hunt launch (after 3 paying customers)
5. HN Show HN post (after first cross-module demo)
6. dbt Community Slack + Data Engineering Weekly (PipelineGhost)
7. VS Code Extension Marketplace (SpecMind + FlowAudit extensions)

---

## 20. YC application checklist

### 20.1 Required before applying (YC W27, ~October 2026)

- [ ] 3+ paying customers (not trials, not design partners — paying)
- [ ] MRR ≥ $3,000
- [ ] At least one cross-module intelligence story captured in writing with metrics
- [ ] 90-second demo video showing: install → first blocked deploy or anomaly → cross-module insight
- [ ] Live product at `app.opcortex.dev` (not a staging URL)
- [ ] GitHub repo with recent commit history showing active development
- [ ] opcortex.dev landing page with pricing and waitlist

### 20.2 Key application answers (draft)

**What does your company make?**
OpsCortex is an operational intelligence platform for engineering organizations. It connects seven AI-powered modules — API contract inference, business logic drift detection, decision knowledge graphs, self-healing data pipelines, per-tenant cost intelligence, autonomous database migrations, and LLM token observability — into a single intelligence graph. Engineering teams install one module in 10 minutes and prevent their next production incident. As they add modules, the platform compounds: a breaking API change surfaces the decision that explains it, the revenue at risk if it breaks, and the pipelines that will fail downstream. No existing product connects these signals.

**How do you make money?**
SaaS subscription. Free tier (one module, limited usage) for PLG growth. Team tier at $699/month for three modules. Platform tier at $1,999/month for all seven. Enterprise contracts at $5,000–$15,000/month for SSO, on-prem deployment, and dedicated SLAs. Revenue model validated: customers renew because the intelligence graph compounds over time — switching cost equals six months of accumulated organizational knowledge.

**Why is this the right time?**
Three infrastructure shifts converged in 2024–2025: LLMs can now reason about code semantics and business rules with production-grade fidelity; Kafka, Envoy, and OpenTelemetry became the standard inter-service communication and observability stack at thousands of companies, giving OpsCortex natural tap points for every signal it needs; and microservices architectures crossed a complexity threshold where manual discipline around contracts, decisions, and costs has completely broken down. The tools companies use to orchestrate services (Airflow, dbt, GitHub Actions) are now mature enough to support a remediation layer on top of them. The gap between infrastructure complexity and operational intelligence has never been wider.

**Why you?**
Aryan Suthar is a Senior Software Engineer at Avnet (Arizona) where he built a Kafka pipeline processing 2M+ daily transactions, architected RAG pipelines with LangChain and vector databases, and designed GraphQL aggregation layers across multi-source data. Prior to that, 3.5 years at Orion Technolab building Java/Spring Boot microservices and React frontends. MS Software Engineering from Arizona State University (May 2026, GPA 3.8). Every component of OpsCortex maps to production work already shipped.

---

*Document version 1.0.0 · Copyright © 2026 Aryan Suthar · All rights reserved · aryanrajendrasuthar@gmail.com*
