import pyotp

from contractmesh.core.security import totp


def test_verify_accepts_valid_code():
    secret = totp.generate_secret()
    code = pyotp.TOTP(secret).now()
    assert totp.verify_code(secret, code)


def test_verify_rejects_invalid_code():
    secret = totp.generate_secret()
    assert not totp.verify_code(secret, "000000")


def test_provisioning_uri_includes_issuer_and_email():
    secret = totp.generate_secret()
    uri = totp.provisioning_uri(secret, email="user@example.com")
    assert "user%40example.com" in uri or "user@example.com" in uri
    assert "OpsCortex" in uri
