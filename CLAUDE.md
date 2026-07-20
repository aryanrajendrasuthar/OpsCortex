# CLAUDE.md

Guidance for Claude Code (or any future contributor) working in this repository.

## What this repo is

OpsCortex is a planned 7-module operational intelligence platform. The full vision is documented in `OpsCortex_Master_Project_Plan.md` at the repo root — read it for product context, but **do not treat its infrastructure choices (Kafka, Neo4j, Elasticsearch, Java, Kubernetes) as the current implementation**. What's actually built is deliberately simpler; see `docs/adr/` for why, especially ADR 0002.

**Implemented**: `modules/contractmesh/` — a working, tested MVP of Module 1.
**Not implemented**: `modules/{tenanttrace,specmind,flowaudit,pipelineghost,schemashift,contextiq}/` are README-only stubs. Don't add code there without first writing the ADR that justifies deviating from (or following) the ContractMesh pattern.

## Tech stack (as actually built, not as planned)

- Backend: Python 3.12, FastAPI, SQLAlchemy 2.0 (async), Alembic, PostgreSQL, Redis (rate limiting only). No Kafka, no Neo4j, no Elasticsearch, no Java.
- Frontend: Next.js (App Router), TypeScript, Tailwind — one app, `apps/dashboard`.
- Package management: `uv` for Python (`pyproject.toml` per package), `pnpm` workspaces + Turborepo for the JS side.
- Local dev / CI: Docker Compose only — no Kubernetes, no Terraform, no Helm at this stage.

## Repo layout

```
modules/contractmesh/
  src/contractmesh/core/        # config, db, models, schemas, security/, pii.py, inference/
  src/contractmesh/api/         # FastAPI app: routers/, middleware/, deps.py
  src/contractmesh/worker/      # background inference worker (Postgres-outbox consumer)
  alembic/                      # DB migrations
  tests/{unit,integration,e2e}/
  github-action/                # composite GitHub Action calling /api/v1/validate
  docs/                         # module-specific docs (quick start, architecture, api-reference, security...)
modules/contractmesh/sdk/       # separate installable package: opcortex-contractmesh (httpx-only deps)
examples/demo-service/          # instrumented provider + consumer apps proving the golden path
scripts/demo/walkthrough.py     # runs the golden path end-to-end against a live docker-compose stack
apps/dashboard/                 # Next.js dashboard
docs/adr/                       # architecture decision records — read before changing an established pattern
```

## Common commands

```bash
# Backend (from modules/contractmesh/)
uv sync                                        # install deps
uv run alembic upgrade head                    # apply migrations
uv run uvicorn contractmesh.api.main:app --reload --port 8000
uv run python -m contractmesh.worker.main      # run the inference worker
uv run pytest                                  # unit + integration tests
uv run ruff check . && uv run mypy .

# SDK (from modules/contractmesh/sdk/)
uv sync && uv run pytest

# Dashboard (from apps/dashboard/)
pnpm install
pnpm dev
pnpm lint && pnpm tsc --noEmit

# Full stack, local
docker compose up --build
python scripts/demo/walkthrough.py             # golden path: baseline -> breaking change -> blocked deploy

# Everything CI runs
# see .github/workflows/ci.yml
```

## Conventions

- Commit messages: `<type>(<scope>): <subject>` — types: feat|fix|docs|style|refactor|perf|test|chore|security; scopes: contractmesh|sdk|dashboard|infra|docs (see `CONTRIBUTING.md`).
- Every new architectural decision that deviates from `OpsCortex_Master_Project_Plan.md`, or that isn't obvious from the code, gets an ADR in `docs/adr/` before or alongside the code.
- Every DB query must be scoped by `org_id` derived from the authenticated principal (JWT or API key) — never from client-supplied parameters. This is the project's core IDOR defense; do not weaken it for convenience.
- The deterministic classifier (`core/inference/classifier.py`) must never have its `severity` output altered by the optional LLM enrichment layer — enrichment may only add explanatory text. If you touch either file, keep (and extend, don't remove) the test that asserts identical severity with and without `ANTHROPIC_API_KEY` set.
- No hardcoded secrets, ever — use `.env` (git-ignored) locally and the documented env vars in `.env.example`. Never commit `.secrets/` or any `.pem` file.
- Keep code minimal and simple: prefer a few similar lines over a premature abstraction, and don't add config/feature flags for scenarios that can't happen yet.

## Where to look first

- Product context: `OpsCortex_Master_Project_Plan.md`
- Why the stack is simpler than the plan: `docs/adr/0002-single-stack-mvp-defer-kafka-neo4j-elasticsearch-java.md`
- System design as built: `ARCHITECTURE.md`
- Security posture and what's deferred: `SECURITY.md`
- ContractMesh specifics: `modules/contractmesh/docs/`
