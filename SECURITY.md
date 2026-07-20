# Security

## Reporting a vulnerability

Email **security@opcortex.dev** (or aryanrajendrasuthar@gmail.com if that inbox isn't yet active). Reports are acknowledged within 48 hours; confirmed critical vulnerabilities are patched within 72 hours of reproduction. Please do not open a public GitHub issue for a suspected vulnerability.

## Honest framing

No system is provably unbreakable, and any claim to the contrary should be treated with suspicion. What's implemented here is defense-in-depth aimed at a real, achievable bar: no *easy* unauthorized access, no known weak points, least-privilege by default, and a system that fails safely and logs the failure rather than failing open silently.

## What's implemented

| Control | Implementation |
|---|---|
| Password auth | Argon2id hashing |
| Machine auth | API keys, `ocm_live_<random>` prefix + SHA-256 hash at rest, shown once at creation |
| Tokens | JWT RS256 (PyJWT, `algorithms=["RS256"]` pinned at verification — never trusts the token's own `alg`), 15-min access / 7-day refresh |
| Refresh token safety | Rotation on every use; replay of a revoked/already-replaced token revokes the entire token family |
| MFA | TOTP (`pyotp`) enforced for `owner`/`admin` roles |
| Session/cookie | Refresh token as `httpOnly; Secure; SameSite=Strict` cookie — never exposed to JavaScript |
| RBAC | Enforced at API middleware (FastAPI dependency), not in business logic |
| IDOR prevention | Every query scoped by `org_id` extracted from the authenticated principal, never from client-supplied parameters — enforced on reads and writes alike |
| Rate limiting | slowapi + Redis, keyed by identity (`user_id`/`api_key_id`), not only IP; a tighter per-email backoff on login specifically |
| Input validation | Pydantic v2 on every endpoint |
| Request size limits | `/ingest` rejects bodies over `CONTRACTMESH_MAX_INGEST_BODY_BYTES` (default 256KB) before JSON parsing |
| PII handling | Regex-based scrubber (email, phone, SSN, credit card patterns) runs client-side (SDK) and server-side (API) before persistence |
| Encryption at rest | AES-256-GCM (application layer) on `TrafficSample.request_body`/`response_body` |
| SQL injection | SQLAlchemy parameterized queries only; no raw string interpolation |
| CORS | Exact-origin whitelist via `CONTRACTMESH_CORS_ORIGINS`; no wildcards |
| Security headers | `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy: geolocation=()`, CSP |
| Audit logging | `AuditLog` table records login, API key creation, violation resolution, and CI override use |
| Secrets | `.env`-only locally (git-ignored), never hardcoded; dev JWT keypair generated on demand into git-ignored `.secrets/`, never committed |
| Dependency/secret scanning (CI) | pip-audit, npm audit, license-compliance check (blocks GPL/AGPL/SSPL per plan §3.3), gitleaks, CodeQL, Bandit, Semgrep (`p/security-audit`), Trivy on the container image |

## Deliberate deferrals (documented, not accidental)

| Item | Why deferred | Tracked in |
|---|---|---|
| MFA recovery codes | Account-recovery UX gap, not a security gap — a locked-out admin needs manual reset today | ADR 0005 |
| Field encryption key rotation / KMS envelope encryption | No production customer data yet; single static key is acceptable for the MVP | ADR 0007 |
| Kafka / Neo4j / Elasticsearch / Kubernetes hardening (network policies, pod-to-pod RBAC, IMDSv2, etc.) | That infrastructure isn't deployed yet — see ADR 0002 | ADR 0002 |
| Snyk SCA scanning | Requires a paid token; pip-audit + npm audit + Dependabot substantially cover the same gap for free | `.github/workflows/ci.yml` |

## Never logged

Passwords, API keys (beyond their public prefix), JWTs, PII, raw SQL with bound values, and LLM prompt contents are never written to logs.
