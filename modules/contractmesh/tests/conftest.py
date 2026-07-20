import base64
import os
import secrets

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa


@pytest.fixture(scope="session", autouse=True)
def _test_environment(tmp_path_factory):
    """Ephemeral per-test-session JWT keypair and field-encryption key.

    Tests must never depend on committed key material — see docs/adr/0005.
    """
    key_dir = tmp_path_factory.mktemp("jwt_keys")
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.TraditionalOpenSSL,
        encryption_algorithm=serialization.NoEncryption(),
    )
    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    private_path = key_dir / "jwt_private.pem"
    public_path = key_dir / "jwt_public.pem"
    private_path.write_bytes(private_pem)
    public_path.write_bytes(public_pem)

    os.environ["CONTRACTMESH_JWT_PRIVATE_KEY_PATH"] = str(private_path)
    os.environ["CONTRACTMESH_JWT_PUBLIC_KEY_PATH"] = str(public_path)
    os.environ["CONTRACTMESH_FIELD_ENCRYPTION_KEY"] = base64.b64encode(
        secrets.token_bytes(32)
    ).decode()
    os.environ.setdefault(
        "DATABASE_URL",
        "postgresql+asyncpg://opcortex:opcortex@localhost:5432/contractmesh_test",
    )
    os.environ.setdefault("REDIS_URL", "redis://localhost:6379/1")
    os.environ.pop("ANTHROPIC_API_KEY", None)

    from contractmesh.core.config import get_settings

    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
