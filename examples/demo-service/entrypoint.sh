#!/usr/bin/env sh
# Waits for scripts/demo/seed.py (running as the `seed` compose service) to
# write the demo API key to the shared volume, then execs the real command
# with CONTRACTMESH_API_KEY set. This is what lets provider/consumer start
# without needing an API key to exist yet.
set -e

SEED_PATH="${SEED_OUTPUT_PATH:-/shared/demo_api_key}"

until [ -f "$SEED_PATH" ]; do
  echo "waiting for demo API key to be seeded at $SEED_PATH..."
  sleep 1
done

export CONTRACTMESH_API_KEY="$(cat "$SEED_PATH")"
exec "$@"
