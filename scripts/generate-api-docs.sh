#!/usr/bin/env bash
# Dumps the current OpenAPI spec to a local file for offline review. Requires
# the API service to be running (`docker compose up` or a local uvicorn).
# Not committed to the repo — see modules/contractmesh/docs/api-reference.md
# for why (it would drift from the code).
set -euo pipefail

API_URL="${CONTRACTMESH_API_URL:-http://localhost:8000}"
OUTPUT="${1:-openapi.json}"

curl -sf "${API_URL}/openapi.json" -o "${OUTPUT}"
echo "Wrote ${OUTPUT}"
