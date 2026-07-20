# ContractMesh — GitHub Action

Located at `modules/contractmesh/github-action/`. A composite action, stdlib-Python only (no dependency install step needed on the runner).

```yaml
- uses: ./modules/contractmesh/github-action
  # or, once published: opcortex/contractmesh-action@v1
  with:
    service-name: order-service
    version: ${{ github.sha }}
    api-key: ${{ secrets.OPCORTEX_API_KEY }}
    api-url: https://api.opcortex.dev   # or your self-hosted URL
    fail-on-breaking: true
    slack-notify: true
    slack-webhook-url: ${{ secrets.SLACK_WEBHOOK_URL }}
```

| Input | Required | Default | Notes |
|---|---|---|---|
| `service-name` | yes | — | Must match the `service_name` your SDK middleware is configured with |
| `version` | yes | — | Typically `${{ github.sha }}` |
| `api-key` | yes | — | An API key with at least `api_key` role scope |
| `api-url` | no | `https://api.opcortex.dev` | |
| `fail-on-breaking` | no | `true` | Setting this to `false` does **not** silently pass — the breaking change and the override are both recorded in ContractMesh's audit log (see `ARCHITECTURE.md`) |
| `slack-notify` | no | `false` | Posts a message when a breaking change is detected |
| `slack-webhook-url` | no | — | Required if `slack-notify: true` |

Exit code is non-zero whenever validation fails and wasn't overridden, so it composes normally with any CI system's default fail-the-job behavior.
