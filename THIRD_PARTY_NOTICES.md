# Third-party notices

Per `OpsCortex_Master_Project_Plan.md` §3.3, only MIT, Apache-2.0, BSD-2/3-Clause, ISC, and MPL-2.0 (file-level) dependencies are permitted; GPL (any version), AGPL, and SSPL are prohibited. CI enforces this automatically (`pip-licenses` and `license-checker` in `.github/workflows/ci.yml`) — this file is a human-readable summary of the direct dependencies in use, not the source of truth (the CI check is).

## Python (`modules/contractmesh`, `modules/contractmesh/sdk`)

| Package | License |
|---|---|
| fastapi | MIT |
| uvicorn | BSD-3-Clause |
| sqlalchemy | MIT |
| asyncpg | Apache-2.0 |
| alembic | MIT |
| pydantic / pydantic-settings | MIT |
| argon2-cffi | MIT |
| pyjwt | MIT |
| pyotp | MIT |
| cryptography | Apache-2.0 / BSD-3-Clause (dual) |
| slowapi | MIT |
| redis-py | MIT |
| genson | MIT |
| httpx | BSD-3-Clause |
| anthropic (optional enrichment client) | MIT |
| pytest / pytest-asyncio | MIT |
| ruff | MIT |
| mypy | MIT |

## JavaScript/TypeScript (`apps/dashboard`)

| Package | License |
|---|---|
| next | MIT |
| react / react-dom | MIT |
| typescript | Apache-2.0 |
| tailwindcss | MIT |
| eslint | MIT |
| prettier | MIT |

Update this file when adding a new direct dependency; CI will fail the build regardless if an added dependency's license isn't on the permitted list.
