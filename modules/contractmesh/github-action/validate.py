#!/usr/bin/env python3
"""Standalone CI validator — stdlib only, no dependency install step needed.

Calls ContractMesh's /api/v1/validate endpoint and fails the build (exit 1)
on an unresolved breaking change, unless CONTRACTMESH_FAIL_ON_BREAKING is
false — in which case the override is still recorded server-side (see
docs/adr and ARCHITECTURE.md: an override is never a silent pass).
"""

import json
import os
import sys
import urllib.error
import urllib.request


def _env(name: str, default: str | None = None) -> str:
    value = os.environ.get(name, default)
    if value is None:
        print(f"::error::missing required environment variable {name}")
        sys.exit(1)
    return value


def _write_output(name: str, value: str) -> None:
    output_file = os.environ.get("GITHUB_OUTPUT")
    if output_file:
        with open(output_file, "a") as f:
            f.write(f"{name}={value}\n")


def notify_slack(webhook_url: str, message: str) -> None:
    if not webhook_url:
        return
    try:
        req = urllib.request.Request(
            webhook_url,
            data=json.dumps({"text": message}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        urllib.request.urlopen(req, timeout=5)  # noqa: S310 - fixed https webhook target
    except urllib.error.URLError as exc:
        print(f"::warning::failed to post Slack notification: {exc}")


def main() -> int:
    service_name = _env("CONTRACTMESH_SERVICE_NAME")
    version = _env("CONTRACTMESH_VERSION")
    api_key = _env("CONTRACTMESH_API_KEY")
    api_url = _env("CONTRACTMESH_API_URL", "https://api.opcortex.dev").rstrip("/")
    fail_on_breaking = _env("CONTRACTMESH_FAIL_ON_BREAKING", "true").lower() == "true"
    slack_notify = _env("CONTRACTMESH_SLACK_NOTIFY", "false").lower() == "true"
    slack_webhook_url = os.environ.get("CONTRACTMESH_SLACK_WEBHOOK_URL", "")

    payload = json.dumps(
        {
            "service_name": service_name,
            "version": version,
            "override_breaking": not fail_on_breaking,
        }
    ).encode()

    req = urllib.request.Request(
        f"{api_url}/api/v1/validate",
        data=payload,
        headers={"Content-Type": "application/json", "X-API-Key": api_key},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:  # noqa: S310
            result = json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        print(f"::error::ContractMesh validate call failed: {exc.code} {exc.read().decode()}")
        return 1
    except urllib.error.URLError as exc:
        print(f"::error::could not reach ContractMesh at {api_url}: {exc}")
        return 1

    if result["baseline"]:
        print(f"ContractMesh: baseline established for '{service_name}' — no violations possible yet.")
        _write_output("passed", "true")
        return 0

    for v in result["breaking_violations"]:
        print(f"::error::BREAKING: {v['field_path']} — {v['description']}")
    for v in result["additive_violations"]:
        print(f"::notice::additive change: {v['field_path']} — {v['description']}")

    if result["breaking_violations"] and slack_notify:
        notify_slack(
            slack_webhook_url,
            f"ContractMesh detected {len(result['breaking_violations'])} breaking change(s) "
            f"in `{service_name}` version `{version}`.",
        )

    _write_output("passed", str(result["passed"]).lower())

    if not result["passed"]:
        print(f"::error::ContractMesh validation failed for '{service_name}' version '{version}'.")
        return 1

    if result.get("overridden"):
        print(
            "::warning::breaking changes were present but overridden by fail-on-breaking=false "
            "— this override is recorded in ContractMesh's audit log."
        )
    else:
        print(f"ContractMesh validation passed for '{service_name}' version '{version}'.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
