#!/usr/bin/env bash
# Generates a local-development-only RSA keypair for signing JWTs, if one
# doesn't already exist. Never commit the output — .secrets/ is git-ignored.
# CI never uses this script; it generates an ephemeral keypair per test session.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
SECRETS_DIR="${REPO_ROOT}/.secrets"
PRIVATE_KEY="${SECRETS_DIR}/jwt_private.pem"
PUBLIC_KEY="${SECRETS_DIR}/jwt_public.pem"

mkdir -p "${SECRETS_DIR}"

if [[ -f "${PRIVATE_KEY}" && -f "${PUBLIC_KEY}" ]]; then
  echo "Dev JWT keypair already exists at ${SECRETS_DIR}, leaving it in place."
  exit 0
fi

openssl genrsa -out "${PRIVATE_KEY}" 2048
openssl rsa -in "${PRIVATE_KEY}" -pubout -out "${PUBLIC_KEY}"
chmod 600 "${PRIVATE_KEY}"

echo "Generated dev JWT keypair at ${SECRETS_DIR} (git-ignored, never commit)."
