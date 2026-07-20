#!/usr/bin/env bash
# One-time setup: applies the `main` branch protection rules described in
# OpsCortex_Master_Project_Plan.md §4.2 via the GitHub API (this isn't
# expressible in a workflow YAML file). Requires `gh auth login` and admin
# on the repository. Not run automatically by CI or by any agent — review
# and run it yourself.
set -euo pipefail

REPO="${1:?Usage: $0 <owner>/<repo>}"

gh api \
  --method PUT \
  -H "Accept: application/vnd.github+json" \
  "/repos/${REPO}/branches/main/protection" \
  -f "required_status_checks[strict]=true" \
  -f "required_status_checks[contexts][]=lint-py" \
  -f "required_status_checks[contexts][]=lint-js" \
  -f "required_status_checks[contexts][]=test-py" \
  -f "required_status_checks[contexts][]=security-secrets" \
  -f "required_status_checks[contexts][]=security-sast" \
  -f "required_status_checks[contexts][]=security-deps" \
  -F "enforce_admins=true" \
  -F "required_pull_request_reviews[required_approving_review_count]=1" \
  -F "restrictions=null" \
  -F "allow_force_pushes=false" \
  -F "allow_deletions=false"

echo "Branch protection applied to ${REPO}#main."
