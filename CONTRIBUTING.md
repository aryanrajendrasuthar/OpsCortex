# Contributing

This is currently a single-owner, proprietary codebase (see `LICENSE`). These conventions exist so the codebase stays consistent and reviewable as it grows.

## Branching

| Branch | Purpose |
|---|---|
| `main` | Production-ready code. Protected: PR + passing CI required, no force-push. |
| `feature/*` | New features |
| `fix/*` | Bug fixes |

Run `scripts/setup-branch-protection.sh` once (requires `gh auth login` and admin on the repo) to apply the `main` protection rules via the GitHub API — this is not expressible in a workflow YAML file.

## Commit messages

```
<type>(<scope>): <subject>

<body>
```

- Types: `feat | fix | docs | style | refactor | perf | test | chore | security`
- Scopes: `contractmesh | sdk | dashboard | infra | docs`

## Before opening a PR

- `uv run ruff check . && uv run mypy .` and `pnpm lint && pnpm tsc --noEmit` pass locally.
- `uv run pytest` passes, including the golden-path e2e test.
- Install the pre-commit hooks once: `pre-commit install` (see `.pre-commit-config.yaml`) — catches secrets, lint, and type issues before they reach CI.
- New architectural decisions, or deviations from `OpsCortex_Master_Project_Plan.md`, are recorded as an ADR in `docs/adr/`.
- No hardcoded secrets. `.env.example` is updated if you add a new environment variable.

## CI gates (see `.github/workflows/ci.yml`)

Lint, type-check, unit + integration + golden-path e2e tests, secret scanning (gitleaks), SAST (CodeQL, Bandit, Semgrep), dependency + license auditing (pip-audit, npm audit, license-compliance), and container image scanning (Trivy) all run on every PR and must pass before merge.
