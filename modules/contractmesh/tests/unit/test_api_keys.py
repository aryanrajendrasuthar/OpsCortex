from contractmesh.core.security.api_keys import generate_api_key, hash_api_key


def test_generated_key_has_expected_prefix():
    full_key, prefix, key_hash = generate_api_key()
    assert full_key.startswith("ocm_live_")
    assert prefix == "ocm_live_"
    assert key_hash == hash_api_key(full_key)


def test_generated_keys_are_unique():
    key_a, _, _ = generate_api_key()
    key_b, _, _ = generate_api_key()
    assert key_a != key_b


def test_hash_does_not_reveal_the_key():
    full_key, _, key_hash = generate_api_key()
    assert full_key not in key_hash
