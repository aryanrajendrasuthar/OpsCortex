# Changelog

All notable changes to this project are documented here. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versioning follows [SemVer 2.0.0](https://semver.org/).

## [Unreleased]

### Added
- Initial monorepo scaffold: licensing, root documentation, and architecture decision records.
- ContractMesh (Module 1) MVP: deterministic API contract inference from sampled traffic, breaking-change classifier, deploy validation endpoint, JWT + API key auth with RBAC, GitHub Action CI gate, Python SDK middleware, and a minimal Next.js dashboard.
- Stub placeholders for the six remaining planned modules (TenantTrace, SpecMind, FlowAudit, PipelineGhost, SchemaShift, ContextIQ).
- CI/CD: lint, test, and security gates (gitleaks, CodeQL, Bandit, Semgrep, pip-audit, npm audit, license compliance, Trivy).
