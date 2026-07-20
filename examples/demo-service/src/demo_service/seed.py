"""One-shot seeder for the golden-path demo: registers (or logs into) a fixed
demo org and mints an API key, writing it to a shared volume so the provider
and consumer containers can pick it up on startup (see entrypoint.sh). This
avoids the chicken-and-egg problem of needing an API key before the API
service that issues it has even started.
"""

import os
import time

import httpx

API_URL = os.environ.get("CONTRACTMESH_API_URL", "http://api:8000")
OUTPUT_PATH = os.environ.get("SEED_OUTPUT_PATH", "/shared/demo_api_key")
EMAIL = "demo-owner@example.com"
PASSWORD = "DemoWalkthrough!2026"
ORG_NAME = "Demo Org"


def _wait_for_api() -> None:
    for _ in range(30):
        try:
            httpx.get(f"{API_URL}/api/v1/health", timeout=2).raise_for_status()
            return
        except httpx.HTTPError:
            time.sleep(2)
    raise RuntimeError(f"API at {API_URL} did not become healthy in time")


def main() -> None:
    _wait_for_api()

    if os.path.exists(OUTPUT_PATH):
        print("Demo API key already seeded; skipping.")
        return

    register_resp = httpx.post(
        f"{API_URL}/api/v1/auth/register",
        json={"org_name": ORG_NAME, "email": EMAIL, "password": PASSWORD},
    )
    if register_resp.status_code == 409:
        login_resp = httpx.post(
            f"{API_URL}/api/v1/auth/login", json={"email": EMAIL, "password": PASSWORD}
        )
        login_resp.raise_for_status()
        access_token = login_resp.json()["access_token"]
    else:
        register_resp.raise_for_status()
        access_token = register_resp.json()["access_token"]

    key_resp = httpx.post(
        f"{API_URL}/api/v1/auth/api-keys",
        json={"name": "demo-walkthrough"},
        headers={"Authorization": f"Bearer {access_token}"},
    )
    key_resp.raise_for_status()
    api_key = key_resp.json()["api_key"]

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w") as f:
        f.write(api_key)
    print(f"Seeded demo API key to {OUTPUT_PATH}.")


if __name__ == "__main__":
    main()
