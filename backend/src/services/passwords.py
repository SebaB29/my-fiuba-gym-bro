"""Password hashing with PBKDF2-SHA256 from the standard library.

Stored format: ``pbkdf2_sha256$<iterations>$<salt_hex>$<hash_hex>``.

Passwords stored before hashing existed are plain text. They are still accepted,
and `verify_password` reports that they need rehashing so the caller can upgrade
them on the next successful login.
"""

import hashlib
import hmac
import secrets

_ALGORITHM = "pbkdf2_sha256"
_ITERATIONS = 600_000
_PREFIX = f"{_ALGORITHM}$"


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), _ITERATIONS)
    return f"{_ALGORITHM}${_ITERATIONS}${salt}${digest.hex()}"


def is_hashed(stored: str) -> bool:
    return stored.startswith(_PREFIX)


def verify_password(stored: str, candidate: str) -> tuple[bool, bool]:
    """Return (is_valid, needs_rehash)."""
    if not is_hashed(stored):
        # Legacy plain-text password: compare in constant time and ask for an upgrade.
        valid = hmac.compare_digest(stored.encode(), candidate.encode())
        return valid, valid

    try:
        _, iterations, salt_hex, expected_hex = stored.split("$")
        digest = hashlib.pbkdf2_hmac(
            "sha256", candidate.encode(), bytes.fromhex(salt_hex), int(iterations)
        )
    except ValueError:
        return False, False

    valid = hmac.compare_digest(digest.hex(), expected_hex)
    return valid, valid and int(iterations) != _ITERATIONS
