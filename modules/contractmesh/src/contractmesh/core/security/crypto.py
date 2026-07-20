import base64
import json
import os
from functools import lru_cache
from typing import Any

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from contractmesh.core.config import get_settings

_NONCE_SIZE = 12


class FieldEncryptionError(Exception):
    pass


@lru_cache
def _aesgcm() -> AESGCM:
    key_b64 = get_settings().contractmesh_field_encryption_key
    if not key_b64:
        raise FieldEncryptionError(
            "CONTRACTMESH_FIELD_ENCRYPTION_KEY is not set; see .env.example for how to generate one"
        )
    key = base64.b64decode(key_b64)
    if len(key) != 32:
        raise FieldEncryptionError("CONTRACTMESH_FIELD_ENCRYPTION_KEY must decode to 32 bytes")
    return AESGCM(key)


def encrypt_json(value: dict[str, Any] | None) -> bytes | None:
    if value is None:
        return None
    nonce = os.urandom(_NONCE_SIZE)
    plaintext = json.dumps(value).encode()
    ciphertext = _aesgcm().encrypt(nonce, plaintext, associated_data=None)
    return nonce + ciphertext


def decrypt_json(blob: bytes | None) -> dict[str, Any] | None:
    if blob is None:
        return None
    nonce, ciphertext = blob[:_NONCE_SIZE], blob[_NONCE_SIZE:]
    plaintext = _aesgcm().decrypt(nonce, ciphertext, associated_data=None)
    return json.loads(plaintext)
