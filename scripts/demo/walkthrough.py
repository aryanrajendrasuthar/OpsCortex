#!/usr/bin/env python3
"""Golden-path walkthrough: proves ContractMesh's core promise end-to-end
against a live `docker compose up` stack, using stdlib only so it runs with
no setup beyond Python itself.

1. Generates baseline traffic through two instrumented demo services
   (billing-service calling order-service).
2. Waits for the worker to infer a baseline contract.
3. Flips a breaking response-schema change on the provider.
4. Generates more traffic and waits for the worker to detect it.
5. Calls /api/v1/validate — the same call a CI job makes — and confirms it
   reports the breaking change and fails.

Also runnable as a pytest-wrapped e2e test — see tests/e2e/test_golden_path.py.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
API_KEY_PATH = os.path.join(REPO_ROOT, ".secrets", "demo", "demo_api_key")

API_URL = os.environ.get("CONTRACTMESH_API_URL", "http://localhost:8000")
PROVIDER_URL = os.environ.get("DEMO_PROVIDER_URL", "http://localhost:9001")
CONSUMER_URL = os.environ.get("DEMO_CONSUMER_URL", "http://localhost:9002")

TRAFFIC_SAMPLE_COUNT = 25
POLL_TIMEOUT_SECONDS = 60
POLL_INTERVAL_SECONDS = 2


class WalkthroughError(RuntimeError):
    pass


def _request(method: str, url: str, *, json_body: dict | None = None, headers: dict | None = None) -> dict:
    data = json.dumps(json_body).encode() if json_body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    if data is not None:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=10) as resp:  # noqa: S310 - fixed local demo URLs
        body = resp.read()
        return json.loads(body) if body else {}


def _wait_for_api_key(timeout: int = 60) -> str:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if os.path.exists(API_KEY_PATH):
            with open(API_KEY_PATH) as f:
                return f.read().strip()
        print("waiting for demo API key to be seeded (run `docker compose up` first)...")
        time.sleep(2)
    raise WalkthroughError(f"demo API key never appeared at {API_KEY_PATH}")


def _generate_traffic(count: int) -> None:
    for i in range(count):
        try:
            _request("GET", f"{CONSUMER_URL}/invoices/{i + 1}")
        except urllib.error.URLError as exc:
            raise WalkthroughError(f"failed calling demo consumer at {CONSUMER_URL}: {exc}") from exc


def _poll_until(description: str, predicate, timeout: int = POLL_TIMEOUT_SECONDS) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if predicate():
            return
        time.sleep(POLL_INTERVAL_SECONDS)
    raise WalkthroughError(f"timed out waiting for: {description}")


def run() -> None:
    api_key = _wait_for_api_key()
    headers = {"X-API-Key": api_key}

    print("Step 1/4: generating baseline traffic through billing-service -> order-service...")
    _generate_traffic(TRAFFIC_SAMPLE_COUNT)

    def _has_baseline_contract() -> bool:
        contracts = _request("GET", f"{API_URL}/api/v1/contracts", headers=headers)
        return any(
            c["current_version"] is not None and c["path_template"] == "/orders/{order_id}"
            for c in contracts
        )

    print("Waiting for the worker to infer a baseline contract...")
    _poll_until("baseline contract for /orders/{order_id}", _has_baseline_contract)
    print("Baseline contract established.")

    print("Step 2/4: introducing a breaking change (removing customer_email from the response)...")
    _request("POST", f"{PROVIDER_URL}/admin/toggle-breaking")

    print("Step 3/4: generating traffic against the broken provider...")
    _generate_traffic(TRAFFIC_SAMPLE_COUNT)

    def _has_breaking_violation() -> bool:
        violations = _request("GET", f"{API_URL}/api/v1/violations", headers=headers)
        return any(v["severity"] == "breaking" and v["status"] == "open" for v in violations)

    print("Waiting for the worker to detect the breaking change...")
    _poll_until("a breaking violation", _has_breaking_violation)
    print("Breaking change detected.")

    print("Step 4/4: calling /api/v1/validate — the same call a CI job makes...")
    result = _request(
        "POST",
        f"{API_URL}/api/v1/validate",
        json_body={"service_name": "order-service", "version": "demo-breaking-1"},
        headers=headers,
    )
    print(json.dumps(result, indent=2))

    if result["passed"] or not result["breaking_violations"]:
        raise WalkthroughError(
            "expected /api/v1/validate to fail with a breaking violation, but it passed"
        )

    print("\nGolden path confirmed: the breaking change was caught and would block this deploy.")


if __name__ == "__main__":
    try:
        run()
    except WalkthroughError as exc:
        print(f"\nWALKTHROUGH FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
