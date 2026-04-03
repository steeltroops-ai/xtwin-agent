"""Authentication service."""

import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthenticationError, ValidationError
from app.core.security import jwt_handler, password_hasher
from app.features.auth.schemas import (
    PasswordChange,
    TokenResponse,
    UserLogin,
    UserRegister,
)
from app.models import User, UserConfig, UserCredentials
from app.utils.validators import validate_email, validate_password, validate_username

logger = structlog.get_logger()


class AuthService:
    """Authentication service for user registration and login."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize with database session."""
        self.db = db

    async def register_user(self, user_data: UserRegister) -> User:
        """
        Register a new user.

        Args:
            user_data: User registration data

        Returns:
            Created user

        Raises:
            ValidationError: If validation fails or user already exists
        """
        # Validate input
        validate_email(user_data.email)
        validate_username(user_data.username)
        validate_password(user_data.password)

        # Check if user already exists
        existing_user = await self._get_user_by_email(user_data.email)
        if existing_user:
            raise ValidationError("User with this email already exists")

        existing_username = await self._get_user_by_username(user_data.username)
        if existing_username:
            raise ValidationError("Username already taken")

        # Create user
        user = User(
            email=user_data.email,
            username=user_data.username,
            full_name=user_data.full_name,
            is_active=True,
            is_superuser=False,
        )
        self.db.add(user)
        await self.db.flush()

        # Create credentials
        password_hash = password_hasher.hash_password(user_data.password)
        credentials = UserCredentials(
            user_id=user.id,
            password_hash=password_hash,
        )
        self.db.add(credentials)

        # Create default config
        config = UserConfig(user_id=user.id)
        self.db.add(config)

        await self.db.commit()
        await self.db.refresh(user)

        logger.info("user_registered", user_id=user.id, email=user.email)
        return user

    async def login_user(self, login_data: UserLogin) -> TokenResponse:
        """
        Authenticate user and return tokens.

        Args:
            login_data: User login credentials

        Returns:
            Access and refresh tokens

        Raises:
            AuthenticationError: If authentication fails
        """
        # Get user
        user = await self._get_user_by_email(login_data.email)
        if not user:
            raise AuthenticationError("Invalid email or password")

        if not user.is_active:
            raise AuthenticationError("User account is inactive")

        # Get credentials
        result = await self.db.execute(
            select(UserCredentials).where(UserCredentials.user_id == user.id)
        )
        credentials = result.scalar_one_or_none()
        if not credentials:
            raise AuthenticationError("Invalid email or password")

        # Verify password
        if not password_hasher.verify_password(
            login_data.password, credentials.password_hash
        ):
            logger.warning("login_failed", email=login_data.email)
            raise AuthenticationError("Invalid email or password")

        # Generate tokens
        access_token = jwt_handler.create_access_token(subject=user.id)
        refresh_token = jwt_handler.create_refresh_token(subject=user.id)

        logger.info("user_logged_in", user_id=user.id, email=user.email)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
        )

    async def refresh_access_token(self, refresh_token: str) -> TokenResponse:
        """
        Generate new access token from refresh token.

        Args:
            refresh_token: Valid refresh token

        Returns:
            New access and refresh tokens

        Raises:
            AuthenticationError: If refresh token is invalid
        """
        # Decode and verify refresh token
        payload = jwt_handler.decode_token(refresh_token)
        jwt_handler.verify_token_type(payload, "refresh")

        user_id = int(payload["sub"])

        # Verify user still exists and is active
        user = await self._get_user_by_id(user_id)
        if not user or not user.is_active:
            raise AuthenticationError("User not found or inactive")

        # Generate new tokens
        access_token = jwt_handler.create_access_token(subject=user_id)
        new_refresh_token = jwt_handler.create_refresh_token(subject=user_id)

        logger.info("token_refreshed", user_id=user_id)

        return TokenResponse(
            access_token=access_token,
            refresh_token=new_refresh_token,
        )

    async def change_password(
        self, user_id: int, password_data: PasswordChange
    ) -> None:
        """
        Change user password.

        Args:
            user_id: User ID
            password_data: Current and new password

        Raises:
            AuthenticationError: If current password is incorrect
            ValidationError: If new password is invalid
        """
        # Validate new password
        validate_password(password_data.new_password)

        # Get credentials
        result = await self.db.execute(
            select(UserCredentials).where(UserCredentials.user_id == user_id)
        )
        credentials = result.scalar_one_or_none()
        if not credentials:
            raise AuthenticationError("User credentials not found")

        # Verify current password
        if not password_hasher.verify_password(
            password_data.current_password, credentials.password_hash
        ):
            raise AuthenticationError("Current password is incorrect")

        # Update password
        credentials.password_hash = password_hasher.hash_password(
            password_data.new_password
        )
        await self.db.commit()

        logger.info("password_changed", user_id=user_id)

    async def _get_user_by_email(self, email: str) -> User | None:
        """Get user by email."""
        result = await self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def _get_user_by_username(self, username: str) -> User | None:
        """Get user by username."""
        result = await self.db.execute(select(User).where(User.username == username))
        return result.scalar_one_or_none()

    async def _get_user_by_id(self, user_id: int) -> User | None:
        """Get user by ID."""
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()
