"""Integration tests for the auth flow against a real PostgreSQL database
(skipped automatically if one isn't reachable — see conftest.py). Exercises
register -> login -> refresh rotation -> reuse detection end-to-end through
the actual FastAPI app, in-process (no running server needed).
"""

import pytest
from httpx import ASGITransport, AsyncClient

from contractmesh.api.main import app

pytestmark = pytest.mark.usefixtures("db_session")


@pytest.mark.asyncio
async def test_register_login_and_refresh_rotation():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        register_resp = await client.post(
            "/api/v1/auth/register",
            json={"org_name": "Acme", "email": "owner@acmecorp.io", "password": "correct-horse-battery"},
        )
        assert register_resp.status_code == 201
        assert register_resp.json()["access_token"]
        assert "opcortex_refresh_token" in client.cookies

        refresh_resp_1 = await client.post("/api/v1/auth/refresh")
        assert refresh_resp_1.status_code == 200
        first_new_access_token = refresh_resp_1.json()["access_token"]
        assert first_new_access_token

        # The original refresh cookie has now been rotated out. Replaying it
        # (simulating a stolen/duplicated refresh token) must be rejected and
        # must revoke the whole token family (see docs/adr/0005).
        stale_cookie = register_resp.cookies.get("opcortex_refresh_token")
        client.cookies.set("opcortex_refresh_token", stale_cookie)
        replay_resp = await client.post("/api/v1/auth/refresh")
        assert replay_resp.status_code == 401

        # And the token that WAS valid (issued by the first rotation) must
        # also now be revoked, since reuse revokes the entire family.
        current_valid_cookie = refresh_resp_1.cookies.get("opcortex_refresh_token")
        client.cookies.set("opcortex_refresh_token", current_valid_cookie)
        second_attempt = await client.post("/api/v1/auth/refresh")
        assert second_attempt.status_code == 401


@pytest.mark.asyncio
async def test_login_requires_correct_password():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        await client.post(
            "/api/v1/auth/register",
            json={"org_name": "Acme2", "email": "owner2@acmecorp.io", "password": "correct-horse-battery"},
        )
        bad_login = await client.post(
            "/api/v1/auth/login", json={"email": "owner2@acmecorp.io", "password": "wrong-password"}
        )
        assert bad_login.status_code == 401

        good_login = await client.post(
            "/api/v1/auth/login",
            json={"email": "owner2@acmecorp.io", "password": "correct-horse-battery"},
        )
        assert good_login.status_code == 200
        assert good_login.json()["access_token"]
