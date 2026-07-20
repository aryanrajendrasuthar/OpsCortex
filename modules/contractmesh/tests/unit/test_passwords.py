from contractmesh.core.security.passwords import hash_password, verify_password


def test_hash_is_not_the_plaintext():
    assert hash_password("correct-horse-battery-staple") != "correct-horse-battery-staple"


def test_verify_accepts_correct_password():
    hashed = hash_password("correct-horse-battery-staple")
    assert verify_password("correct-horse-battery-staple", hashed)


def test_verify_rejects_wrong_password():
    hashed = hash_password("correct-horse-battery-staple")
    assert not verify_password("wrong-password", hashed)
