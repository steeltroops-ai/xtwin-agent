"""Security utilities for password hashing, encryption, and JWT tokens."""

from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
import structlog
from cryptography.fernet import Fernet
from jose import JWTError, jwt

from app.core.config import settings
from app.core.exceptions import AuthenticationError

logger = structlog.get_logger()


class PasswordHasher:
    """Password hashing using bcrypt."""

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using bcrypt."""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
        return hashed.decode("utf-8")

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        try:
            return bcrypt.checkpw(
                plain_password.encode("utf-8"),
                hashed_password.encode("utf-8"),
            )
        except Exception as e:
            logger.error("password_verification_failed", error=str(e))
            return False


class CredentialEncryption:
    """Encrypt and decrypt sensitive credentials using Fernet."""

    def __init__(self) -> None:
        """Initialize with encryption key from settings."""
        # Ensure key is properly formatted for Fernet
        key = settings.database_encryption_key.encode("utf-8")
        # Fernet requires base64-encoded 32-byte key
        from base64 import urlsafe_b64encode
        import hashlib

        # Hash the key to ensure it's 32 bytes
        hashed_key = hashlib.sha256(key).digest()
        self.fernet = Fernet(urlsafe_b64encode(hashed_key))

    def encrypt(self, value: str) -> str:
        """Encrypt a string value."""
        if not value:
            return ""
        try:
            encrypted = self.fernet.encrypt(value.encode("utf-8"))
            return encrypted.decode("utf-8")
        except Exception as e:
            logger.error("encryption_failed", error=str(e))
            raise

    def decrypt(self, encrypted_value: str) -> str:
        """Decrypt an encrypted string value."""
        if not encrypted_value:
            return ""
        try:
            decrypted = self.fernet.decrypt(encrypted_value.encode("utf-8"))
            return decrypted.decode("utf-8")
        except Exception as e:
            logger.error("decryption_failed", error=str(e))
            raise


class JWTHandler:
    """Handle JWT token creation and validation."""

    @staticmethod
    def create_access_token(
        subject: str | int,
        expires_delta: timedelta | None = None,
        additional_claims: dict[str, Any] | None = None,
    ) -> str:
        """
        Create a JWT access token.

        Args:
            subject: User ID or identifier
            expires_delta: Token expiration time (default from settings)
            additional_claims: Additional data to include in token

        Returns:
            Encoded JWT token
        """
        if expires_delta is None:
            expires_delta = timedelta(minutes=settings.access_token_expire_minutes)

        expire = datetime.now(timezone.utc) + expires_delta

        to_encode = {
            "sub": str(subject),
            "exp": expire,
            "iat": datetime.now(timezone.utc),
            "type": "access",
        }

        if additional_claims:
            to_encode.update(additional_claims)

        encoded_jwt = jwt.encode(
            to_encode,
            settings.secret_key,
            algorithm="HS256",
        )
        return encoded_jwt

    @staticmethod
    def create_refresh_token(
        subject: str | int,
        expires_delta: timedelta | None = None,
    ) -> str:
        """
        Create a JWT refresh token.

        Args:
            subject: User ID or identifier
            expires_delta: Token expiration time (default from settings)

        Returns:
            Encoded JWT token
        """
        if expires_delta is None:
            expires_delta = timedelta(days=settings.refresh_token_expire_days)

        expire = datetime.now(timezone.utc) + expires_delta

        to_encode = {
            "sub": str(subject),
            "exp": expire,
            "iat": datetime.now(timezone.utc),
            "type": "refresh",
        }

        encoded_jwt = jwt.encode(
            to_encode,
            settings.secret_key,
            algorithm="HS256",
        )
        return encoded_jwt

    @staticmethod
    def decode_token(token: str) -> dict[str, Any]:
        """
        Decode and validate a JWT token.

        Args:
            token: JWT token string

        Returns:
            Decoded token payload

        Raises:
            AuthenticationError: If token is invalid or expired
        """
        try:
            payload = jwt.decode(
                token,
                settings.secret_key,
                algorithms=["HS256"],
            )
            return payload
        except JWTError as e:
            logger.warning("jwt_decode_failed", error=str(e))
            raise AuthenticationError("Invalid or expired token") from e

    @staticmethod
    def verify_token_type(payload: dict[str, Any], expected_type: str) -> None:
        """
        Verify token type matches expected type.

        Args:
            payload: Decoded token payload
            expected_type: Expected token type ("access" or "refresh")

        Raises:
            AuthenticationError: If token type doesn't match
        """
        token_type = payload.get("type")
        if token_type != expected_type:
            raise AuthenticationError(
                f"Invalid token type. Expected {expected_type}, got {token_type}"
            )


# Global instances
password_hasher = PasswordHasher()
credential_encryption = CredentialEncryption()
jwt_handler = JWTHandler()
