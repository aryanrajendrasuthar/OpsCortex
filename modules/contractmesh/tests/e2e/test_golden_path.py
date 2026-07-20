"""Runs scripts/demo/walkthrough.py against a live docker-compose stack.

Requires `docker compose -f docker-compose.yml -f docker-compose.test.yml up`
(or the equivalent CI step) to already be running — see .github/workflows/ci.yml.
Skipped automatically if the API isn't reachable, so it never fails a plain
`pytest` run in an environment without the full stack up.
"""

import importlib.util
import os
import sys
import urllib.error
import urllib.request

import pytest

REPO_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
)
WALKTHROUGH_PATH = os.path.join(REPO_ROOT, "scripts", "demo", "walkthrough.py")


def _api_reachable() -> bool:
    try:
        urllib.request.urlopen("http://localhost:8000/api/v1/health", timeout=2)  # noqa: S310
        return True
    except urllib.error.URLError:
        return False


@pytest.mark.skipif(not _api_reachable(), reason="full docker-compose stack is not running")
def test_golden_path_blocks_breaking_change():
    spec = importlib.util.spec_from_file_location("walkthrough", WALKTHROUGH_PATH)
    walkthrough = importlib.util.module_from_spec(spec)
    sys.modules["walkthrough"] = walkthrough
    spec.loader.exec_module(walkthrough)

    walkthrough.run()  # raises WalkthroughError (subclass of RuntimeError) on failure
