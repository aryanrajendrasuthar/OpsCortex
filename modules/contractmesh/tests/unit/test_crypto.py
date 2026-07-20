import pytest
from cryptography.exceptions import InvalidTag

from contractmesh.core.security.crypto import decrypt_json, encrypt_json


def test_encrypt_decrypt_roundtrip():
    payload = {"customer_email": "a@example.com", "amount": 42.5}
    blob = encrypt_json(payload)
    assert blob is not None
    assert decrypt_json(blob) == payload


def test_encrypt_none_returns_none():
    assert encrypt_json(None) is None
    assert decrypt_json(None) is None


def test_ciphertext_does_not_contain_plaintext():
    payload = {"secret_value": "super-sensitive-marker"}
    blob = encrypt_json(payload)
    assert b"super-sensitive-marker" not in blob


def test_tampered_ciphertext_fails_to_decrypt():
    blob = encrypt_json({"a": 1})
    tampered = blob[:-1] + bytes([blob[-1] ^ 0xFF])
    with pytest.raises(InvalidTag):
        decrypt_json(tampered)
