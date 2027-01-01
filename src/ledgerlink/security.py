"""Password hashing and opaque session-token utilities."""

import hashlib
import secrets

from pwdlib import PasswordHash

_password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Hash a password with the recommended Argon2id configuration."""
    return _password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password without exposing hash implementation details."""
    return _password_hasher.verify(password, password_hash)


def create_session_token() -> str:
    """Create a cryptographically secure opaque bearer token."""
    return secrets.token_urlsafe(32)


def hash_session_token(token: str) -> str:
    """Hash a bearer token before it is stored in the database."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
