"""Unit tests for security utilities."""

import pytest
from jose import jwt

from app.core.config import settings
from app.core.exceptions import AuthenticationError
from app.core.security import (
    CredentialEncryption,
    JWTHandler,
    PasswordHasher,
)


class TestPasswordHasher:
    """Tests for password hashing."""

    def test_hash_password(self):
        """Test password hashing."""
        password = "test_password_123"
        hashed = PasswordHasher.hash_password(password)

        assert hashed != password
        assert len(hashed) > 0
        assert hashed.startswith("$2b$")

    def test_verify_password_success(self):
        """Test successful password verification."""
        password = "test_password_123"
        hashed = PasswordHasher.hash_password(password)

        assert PasswordHasher.verify_password(password, hashed) is True

    def test_verify_password_failure(self):
        """Test failed password verification."""
        password = "test_password_123"
        wrong_password = "wrong_password"
        hashed = PasswordHasher.hash_password(password)

        assert PasswordHasher.verify_password(wrong_password, hashed) is False

    def test_different_hashes_for_same_password(self):
        """Test that same password produces different hashes (salt)."""
        password = "test_password_123"
        hash1 = PasswordHasher.hash_password(password)
        hash2 = PasswordHasher.hash_password(password)

        assert hash1 != hash2
        assert PasswordHasher.verify_password(password, hash1)
        assert PasswordHasher.verify_password(password, hash2)


class TestCredentialEncryption:
    """Tests for credential encryption."""

    def test_encrypt_decrypt(self):
        """Test encryption and decryption."""
        encryption = CredentialEncryption()
        original = "sensitive_api_key_12345"

        encrypted = encryption.encrypt(original)
        decrypted = encryption.decrypt(encrypted)

        assert encrypted != original
        assert decrypted == original

    def test_encrypt_empty_string(self):
        """Test encrypting empty string."""
        encryption = CredentialEncryption()
        encrypted = encryption.encrypt("")

        assert encrypted == ""

    def test_decrypt_empty_string(self):
        """Test decrypting empty string."""
        encryption = CredentialEncryption()
        decrypted = encryption.decrypt("")

        assert decrypted == ""

    def test_different_encryptions_for_same_value(self):
        """Test that same value produces different encrypted results."""
        encryption = CredentialEncryption()
        value = "test_value"

        encrypted1 = encryption.encrypt(value)
        encrypted2 = encryption.encrypt(value)

        # Fernet includes timestamp, so encryptions differ
        assert encrypted1 != encrypted2
        assert encryption.decrypt(encrypted1) == value
        assert encryption.decrypt(encrypted2) == value


class TestJWTHandler:
    """Tests for JWT token handling."""

    def test_create_access_token(self):
        """Test access token creation."""
        user_id = 123
        token = JWTHandler.create_access_token(subject=user_id)

        assert token is not None
        assert len(token) > 0

        # Decode without verification to check structure
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=["HS256"],
        )
        assert payload["sub"] == str(user_id)
        assert payload["type"] == "access"
        assert "exp" in payload
        assert "iat" in payload

    def test_create_refresh_token(self):
        """Test refresh token creation."""
        user_id = 123
        token = JWTHandler.create_refresh_token(subject=user_id)

        assert token is not None
        assert len(token) > 0

        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=["HS256"],
        )
        assert payload["sub"] == str(user_id)
        assert payload["type"] == "refresh"

    def test_create_token_with_additional_claims(self):
        """Test token creation with additional claims."""
        user_id = 123
        additional_claims = {"role": "admin", "permissions": ["read", "write"]}

        token = JWTHandler.create_access_token(
            subject=user_id,
            additional_claims=additional_claims,
        )

        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=["HS256"],
        )
        assert payload["role"] == "admin"
        assert payload["permissions"] == ["read", "write"]

    def test_decode_token_success(self):
        """Test successful token decoding."""
        user_id = 123
        token = JWTHandler.create_access_token(subject=user_id)

        payload = JWTHandler.decode_token(token)

        assert payload["sub"] == str(user_id)
        assert payload["type"] == "access"

    def test_decode_invalid_token(self):
        """Test decoding invalid token."""
        invalid_token = "invalid.token.here"

        with pytest.raises(AuthenticationError, match="Invalid or expired token"):
            JWTHandler.decode_token(invalid_token)

    def test_verify_token_type_success(self):
        """Test successful token type verification."""
        payload = {"type": "access", "sub": "123"}

        # Should not raise
        JWTHandler.verify_token_type(payload, "access")

    def test_verify_token_type_failure(self):
        """Test failed token type verification."""
        payload = {"type": "access", "sub": "123"}

        with pytest.raises(AuthenticationError, match="Invalid token type"):
            JWTHandler.verify_token_type(payload, "refresh")

    def test_token_expiration(self):
        """Test that expired tokens are rejected."""
        from datetime import timedelta

        user_id = 123
        # Create token that expires immediately
        token = JWTHandler.create_access_token(
            subject=user_id,
            expires_delta=timedelta(seconds=-1),  # Already expired
        )

        with pytest.raises(AuthenticationError, match="Invalid or expired token"):
            JWTHandler.decode_token(token)
