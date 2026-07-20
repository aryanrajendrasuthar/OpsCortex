# 5. JWT RS256 with refresh rotation, and dev key bootstrap

## Status
Accepted

## Context
`OpsCortex_Master_Project_Plan.md` §5.2 and §13.2 call for JWT RS256, 15-minute access tokens, 7-day refresh tokens, and MFA for admin/owner roles. A naive implementation risks two common, serious mistakes: trusting the `alg` header from the token itself (algorithm-confusion vulnerability), and having no defense if a refresh token is stolen and replayed.

## Decision
- JWTs are signed and verified with **PyJWT**, not `python-jose` (which has had historical algorithm-confusion CVEs). Verification always pins `algorithms=["RS256"]` explicitly — the token's own header is never trusted to select the algorithm.
- Refresh tokens are rotated on every use: each `RefreshToken` row has a `jti`, a `family_id`, and `replaced_by_jti`. On refresh, the old `jti` is marked revoked and a new one issued in the same family. **If a revoked or already-replaced `jti` is presented again, the entire token family is revoked** — the standard signal that a refresh token was stolen and used out of order.
- Refresh tokens are delivered as `httpOnly; Secure; SameSite=Strict` cookies, never exposed to JavaScript.
- TOTP MFA (`pyotp`) is enforced for `owner` and `admin` roles at login, per §13.2. Recovery codes are explicitly deferred (see "Consequences" below) — this is a UX/account-recovery gap, not a security gap, since without them a locked-out admin needs a manual reset by another admin.
- The RSA keypair used to sign tokens is never committed. `scripts/gen-dev-keys.sh` generates one into git-ignored `.secrets/` only if missing, for local development. CI generates an ephemeral keypair per test session via a pytest fixture — tests never depend on committed key material.

## Consequences
- Stolen-refresh-token replay is detected and contained to one token family rather than silently accepted.
- Local dev and CI never share, commit, or depend on a fixed key, closing a common source of accidental secret leakage.
- **Deferred, tracked separately:** MFA recovery codes. Until implemented, a locked-out owner/admin must be reset by another admin directly in the database or via a support-only endpoint (not yet built).
