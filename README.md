# OpsCortex

Operational intelligence platform for engineering organizations. Full product vision: [`OpsCortex_Master_Project_Plan.md`](./OpsCortex_Master_Project_Plan.md).

**Current state**: Module 1, **ContractMesh**, is implemented as a working MVP. The other six planned modules (TenantTrace, SpecMind, FlowAudit, PipelineGhost, SchemaShift, ContextIQ) are documented stubs under `modules/` awaiting their own build. See [`ARCHITECTURE.md`](./ARCHITECTURE.md) for what's actually built versus what the master plan describes long-term, and [`docs/adr/`](./docs/adr/) for the reasoning behind every deliberate simplification.

## What ContractMesh does

Passively infers API contracts from real inter-service traffic and blocks a deploy that would break a downstream consumer — with no manually-authored contract files. See [`modules/contractmesh/docs/README.md`](./modules/contractmesh/docs/README.md) for the quick start.

## Quick start (local dev)

```bash
cp .env.example .env
# fill in CONTRACTMESH_FIELD_ENCRYPTION_KEY (see comment in .env.example for how to generate one)

modules/contractmesh/scripts/gen-dev-keys.sh   # generates a dev-only JWT keypair into .secrets/ (git-ignored)

docker compose up --build
```

This brings up PostgreSQL, Redis, a one-shot migration runner, the ContractMesh API (`:8000`), the inference worker, and the dashboard (`:3000`).

To see the golden path end-to-end — a service instrumented with the SDK, a consumer calling it, a breaking change introduced, and the deploy blocked:

```bash
python scripts/demo/walkthrough.py
```

## Repository structure

```
apps/dashboard/            Next.js dashboard
modules/contractmesh/      Module 1 — fully implemented (api, worker, sdk, github-action, docs, tests)
modules/<other 6>/         Stubs: README only, not yet implemented
examples/demo-service/     Instrumented provider + consumer apps used by the golden-path walkthrough
docs/adr/                  Architecture decision records
scripts/                   Dev tooling (key generation, demo walkthrough, branch protection setup)
```

## Documentation

- [`ARCHITECTURE.md`](./ARCHITECTURE.md) — system design as built
- [`SECURITY.md`](./SECURITY.md) — security posture, vulnerability disclosure, what's deferred and why
- [`CONTRIBUTING.md`](./CONTRIBUTING.md) — branching, commit conventions, CI gates
- [`CHANGELOG.md`](./CHANGELOG.md) — release history
- [`CLAUDE.md`](./CLAUDE.md) — orientation for AI coding assistants working in this repo
- [`modules/contractmesh/docs/`](./modules/contractmesh/docs/) — ContractMesh-specific docs (API reference, configuration, troubleshooting)

## License

Proprietary. Copyright © 2026 Aryan Suthar. All rights reserved. See [`LICENSE`](./LICENSE).
