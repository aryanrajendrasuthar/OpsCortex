import hashlib
import secrets

KEY_PREFIX = "ocm_live_"


def generate_api_key() -> tuple[str, str, str]:
    """Returns (full_key, key_prefix, key_hash). Only full_key is ever shown to the caller."""
    secret = secrets.token_urlsafe(32)
    full_key = f"{KEY_PREFIX}{secret}"
    key_hash = hashlib.sha256(full_key.encode()).hexdigest()
    return full_key, KEY_PREFIX, key_hash


def hash_api_key(full_key: str) -> str:
    return hashlib.sha256(full_key.encode()).hexdigest()
