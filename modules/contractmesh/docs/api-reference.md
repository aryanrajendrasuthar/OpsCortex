# ContractMesh — API reference

The authoritative, always-current spec is served by the running API itself:

- Interactive docs: `http://localhost:8000/docs`
- Raw OpenAPI 3.1 JSON: `http://localhost:8000/openapi.json`

Generate a static copy with `scripts/generate-api-docs.sh` if you need one committed for offline review — it isn't committed here since it would drift from the code.

## Endpoint summary

| Method | Path | Auth | Notes |
|---|---|---|---|
| POST | `/api/v1/auth/register` | none | Creates an org + owner user |
| POST | `/api/v1/auth/login` | none | Returns `mfa_required: true` if TOTP is enabled and no code was sent |
| POST | `/api/v1/auth/refresh` | refresh cookie | Rotates the refresh token; reuse of a stale token revokes the whole family |
| POST | `/api/v1/auth/logout` | refresh cookie | |
| POST | `/api/v1/auth/mfa/enroll` | JWT | Returns a TOTP secret + provisioning URI |
| POST | `/api/v1/auth/mfa/verify` | JWT | |
| POST | `/api/v1/auth/api-keys` | JWT, owner/admin | Full key shown once |
| DELETE | `/api/v1/auth/api-keys/{id}` | JWT, owner/admin | |
| POST | `/api/v1/ingest` | JWT or API key | Called by the SDK middleware, not directly by users |
| GET | `/api/v1/services` | JWT or API key | |
| GET | `/api/v1/services/{id}/consumers` | JWT or API key | |
| GET | `/api/v1/contracts` | JWT or API key | |
| GET | `/api/v1/contracts/{id}` | JWT or API key | |
| GET | `/api/v1/contracts/{id}/versions` | JWT or API key | |
| POST | `/api/v1/contracts/{id}/consumers` | JWT or API key | Manual fallback — see ADR 0006 |
| GET | `/api/v1/violations` | JWT or API key | |
| POST | `/api/v1/violations/{id}/resolve` | JWT or API key | |
| POST | `/api/v1/validate` | JWT or API key | The CI gate call |
| GET | `/api/v1/health` | none | |

All endpoints (except `/health` and auth entry points) require either a `Bearer` JWT or an `X-API-Key` header, and every query is scoped to the caller's `org_id`.
