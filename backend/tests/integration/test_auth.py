"""Integration tests for authentication."""

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthenticationError, ValidationError
from app.core.security import password_hasher
from app.features.auth.schemas import (
    PasswordChange,
    UserLogin,
    UserRegister,
)
from app.features.auth.service import AuthService
from app.models import User, UserConfig, UserCredentials


@pytest.mark.asyncio
async def test_register_user_success(db_session: AsyncSession):
    """Test successful user registration."""
    service = AuthService(db_session)

    user_data = UserRegister(
        email="test@example.com",
        username="testuser",
        password="SecurePass123!",
        full_name="Test User",
    )

    user = await service.register_user(user_data)

    assert user.id is not None
    assert user.email == "test@example.com"
    assert user.username == "testuser"
    assert user.full_name == "Test User"
    assert user.is_active is True
    assert user.is_superuser is False

    # Verify credentials were created
    result = await db_session.execute(
        select(UserCredentials).where(UserCredentials.user_id == user.id)
    )
    credentials = result.scalar_one()
    assert credentials is not None
    assert password_hasher.verify_password("SecurePass123!", credentials.password_hash)

    # Verify config was created
    result = await db_session.execute(
        select(UserConfig).where(UserConfig.user_id == user.id)
    )
    config = result.scalar_one()
    assert config is not None


@pytest.mark.asyncio
async def test_register_duplicate_email(db_session: AsyncSession):
    """Test registration with duplicate email."""
    service = AuthService(db_session)

    user_data = UserRegister(
        email="duplicate@example.com",
        username="user1",
        password="SecurePass123!",
    )

    await service.register_user(user_data)

    # Try to register again with same email
    user_data2 = UserRegister(
        email="duplicate@example.com",
        username="user2",
        password="SecurePass123!",
    )

    with pytest.raises(ValidationError, match="already exists"):
        await service.register_user(user_data2)


@pytest.mark.asyncio
async def test_register_duplicate_username(db_session: AsyncSession):
    """Test registration with duplicate username."""
    service = AuthService(db_session)

    user_data = UserRegister(
        email="user1@example.com",
        username="duplicate",
        password="SecurePass123!",
    )

    await service.register_user(user_data)

    # Try to register again with same username
    user_data2 = UserRegister(
        email="user2@example.com",
        username="duplicate",
        password="SecurePass123!",
    )

    with pytest.raises(ValidationError, match="already taken"):
        await service.register_user(user_data2)


@pytest.mark.asyncio
async def test_login_success(db_session: AsyncSession):
    """Test successful login."""
    service = AuthService(db_session)

    # Register user
    user_data = UserRegister(
        email="login@example.com",
        username="loginuser",
        password="SecurePass123!",
    )
    await service.register_user(user_data)

    # Login
    login_data = UserLogin(
        email="login@example.com",
        password="SecurePass123!",
    )
    tokens = await service.login_user(login_data)

    assert tokens.access_token is not None
    assert tokens.refresh_token is not None
    assert tokens.token_type == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(db_session: AsyncSession):
    """Test login with wrong password."""
    service = AuthService(db_session)

    # Register user
    user_data = UserRegister(
        email="wrongpass@example.com",
        username="wrongpassuser",
        password="SecurePass123!",
    )
    await service.register_user(user_data)

    # Try to login with wrong password
    login_data = UserLogin(
        email="wrongpass@example.com",
        password="WrongPassword123!",
    )

    with pytest.raises(AuthenticationError, match="Invalid email or password"):
        await service.login_user(login_data)


@pytest.mark.asyncio
async def test_login_nonexistent_user(db_session: AsyncSession):
    """Test login with nonexistent user."""
    service = AuthService(db_session)

    login_data = UserLogin(
        email="nonexistent@example.com",
        password="SecurePass123!",
    )

    with pytest.raises(AuthenticationError, match="Invalid email or password"):
        await service.login_user(login_data)


@pytest.mark.asyncio
async def test_login_inactive_user(db_session: AsyncSession):
    """Test login with inactive user."""
    service = AuthService(db_session)

    # Register user
    user_data = UserRegister(
        email="inactive@example.com",
        username="inactiveuser",
        password="SecurePass123!",
    )
    user = await service.register_user(user_data)

    # Deactivate user
    user.is_active = False
    await db_session.commit()

    # Try to login
    login_data = UserLogin(
        email="inactive@example.com",
        password="SecurePass123!",
    )

    with pytest.raises(AuthenticationError, match="inactive"):
        await service.login_user(login_data)


@pytest.mark.asyncio
async def test_refresh_token_success(db_session: AsyncSession):
    """Test successful token refresh."""
    service = AuthService(db_session)

    # Register and login
    user_data = UserRegister(
        email="refresh@example.com",
        username="refreshuser",
        password="SecurePass123!",
    )
    await service.register_user(user_data)

    login_data = UserLogin(
        email="refresh@example.com",
        password="SecurePass123!",
    )
    tokens = await service.login_user(login_data)

    # Refresh token
    new_tokens = await service.refresh_access_token(tokens.refresh_token)

    assert new_tokens.access_token is not None
    assert new_tokens.refresh_token is not None
    assert new_tokens.access_token != tokens.access_token


@pytest.mark.asyncio
async def test_refresh_token_invalid(db_session: AsyncSession):
    """Test token refresh with invalid token."""
    service = AuthService(db_session)

    with pytest.raises(AuthenticationError):
        await service.refresh_access_token("invalid.token.here")


@pytest.mark.asyncio
async def test_change_password_success(db_session: AsyncSession):
    """Test successful password change."""
    service = AuthService(db_session)

    # Register user
    user_data = UserRegister(
        email="changepass@example.com",
        username="changepassuser",
        password="OldPass123!",
    )
    user = await service.register_user(user_data)

    # Change password
    password_data = PasswordChange(
        current_password="OldPass123!",
        new_password="NewPass123!",
    )
    await service.change_password(user.id, password_data)

    # Verify new password works
    login_data = UserLogin(
        email="changepass@example.com",
        password="NewPass123!",
    )
    tokens = await service.login_user(login_data)
    assert tokens is not None


@pytest.mark.asyncio
async def test_change_password_wrong_current(db_session: AsyncSession):
    """Test password change with wrong current password."""
    service = AuthService(db_session)

    # Register user
    user_data = UserRegister(
        email="wrongcurrent@example.com",
        username="wrongcurrentuser",
        password="OldPass123!",
    )
    user = await service.register_user(user_data)

    # Try to change with wrong current password
    password_data = PasswordChange(
        current_password="WrongPass123!",
        new_password="NewPass123!",
    )

    with pytest.raises(AuthenticationError, match="Current password is incorrect"):
        await service.change_password(user.id, password_data)


# Fixtures
@pytest.fixture
async def db_session(db_session_base: AsyncSession):
    """Database session with cleanup."""
    yield db_session_base

    # Cleanup: delete all test users
    await db_session_base.execute(select(User))
    await db_session_base.commit()
