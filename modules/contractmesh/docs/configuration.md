# ContractMesh — configuration reference

All variables below live in `.env` at the repo root (copy from `.env.example`). Never commit a real `.env`.

| Variable | Default | Purpose |
|---|---|---|
| `OPCORTEX_ENV` | `development` | `development` \| `test` \| `production`. Controls whether cookies require `Secure`. |
| `DATABASE_URL` | — | Async PostgreSQL DSN (`postgresql+asyncpg://...`) |
| `REDIS_URL` | — | Used for rate limiting and login backoff |
| `CONTRACTMESH_JWT_PRIVATE_KEY_PATH` / `..._PUBLIC_KEY_PATH` | `.secrets/jwt_*.pem` | RSA keypair for JWT signing — generate with `modules/contractmesh/scripts/gen-dev-keys.sh`, never commit |
| `CONTRACTMESH_ACCESS_TOKEN_TTL_MINUTES` | `15` | Access token lifetime |
| `CONTRACTMESH_REFRESH_TOKEN_TTL_DAYS` | `7` | Refresh token lifetime (rotated on every use — see ADR 0005) |
| `CONTRACTMESH_FIELD_ENCRYPTION_KEY` | — | Base64 32-byte AES-256-GCM key encrypting traffic sample bodies at rest (ADR 0007) |
| `CONTRACTMESH_CORS_ORIGINS` | `http://localhost:3000` | Comma-separated exact-origin whitelist |
| `CONTRACTMESH_MIN_SAMPLES_FOR_INFERENCE` | `20` | Minimum samples in the window before a version can be established/updated |
| `CONTRACTMESH_INFERENCE_WINDOW` | `100` | Sliding window size (most recent processed samples per endpoint) |
| `CONTRACTMESH_SAMPLE_RETENTION_HOURS` | `24` | How long processed traffic samples are kept before the worker purges them |
| `CONTRACTMESH_STRICT_NULLABILITY` | `true` | Whether a field becoming nullable counts as a type-widening change |
| `CONTRACTMESH_MAX_INGEST_BODY_BYTES` | `262144` | Hard cap on `/ingest` request body size |
| `ANTHROPIC_API_KEY` | — | Optional. Enables human-readable violation explanations and rename hints (ADR 0003) — the deterministic gate works fully without it |
| `SLACK_WEBHOOK_URL` | — | Optional. Used by the GitHub Action's `slack-notify: true` input |
| `NEXT_PUBLIC_API_BASE_URL` | `http://localhost:8000` | Dashboard's API base URL |
