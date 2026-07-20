import pytest
import pytest_asyncio
from sqlalchemy import text

from contractmesh.core.config import get_settings
from contractmesh.core.db import Base, get_engine, get_session_factory, reset_engine


@pytest_asyncio.fixture
async def db_session():
    # Refuse to run against anything that doesn't look like a disposable test
    # database — this fixture calls drop_all at teardown, and pointing it at
    # a real dev/prod DATABASE_URL by mistake would destroy real data.
    database_url = get_settings().database_url
    if "test" not in database_url.rsplit("/", 1)[-1]:
        pytest.skip(
            "DATABASE_URL does not name a *_test database — refusing to run "
            "destructive integration tests against it. See docker-compose.test.yml."
        )

    # Each test function gets its own event loop under pytest-asyncio's
    # default scope; a cached engine from a previous test's loop would break
    # here, so start fresh every time (see reset_engine's docstring).
    await reset_engine()
    engine = get_engine()
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception as exc:  # noqa: BLE001 - deliberately broad: any DB unavailability means skip
        pytest.skip(f"PostgreSQL not reachable for integration tests: {exc}")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = get_session_factory()
    async with session_factory() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await reset_engine()
