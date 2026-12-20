from src.services.passwords import hash_password, is_hashed, verify_password


def test_hash_is_not_the_plain_password_and_verifies():
    stored = hash_password("secreto123")
    assert stored != "secreto123"
    assert is_hashed(stored)
    assert verify_password(stored, "secreto123") == (True, False)


def test_wrong_password_is_rejected():
    stored = hash_password("secreto123")
    assert verify_password(stored, "otra") == (False, False)


def test_each_hash_uses_a_fresh_salt():
    assert hash_password("igual") != hash_password("igual")


def test_legacy_plain_text_password_is_accepted_and_flagged_for_upgrade():
    assert verify_password("viejo", "viejo") == (True, True)
    assert verify_password("viejo", "nuevo") == (False, False)


def test_malformed_hash_is_rejected_without_raising():
    assert verify_password("pbkdf2_sha256$abc$zz$yy", "x") == (False, False)
