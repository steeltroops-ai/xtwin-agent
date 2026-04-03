"""Integration tests for user configuration."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, ValidationError
from app.features.user_config.service import UserConfigService
from app.models import User, UserConfig, UserCredentials
from app.schemas.user import UserConfigUpdate


@pytest.fixture
async def test_user(db_session: AsyncSession) -> User:
    """Create a test user with config."""
    user = User(
        email="config_test@example.com",
        username="configtestuser",
        is_active=True,
    )
    db_session.add(user)
    await db_session.flush()

    credentials = UserCredentials(
        user_id=user.id,
        password_hash="test_hash",
    )
    db_session.add(credentials)

    config = UserConfig(user_id=user.id)
    db_session.add(config)

    await db_session.commit()
    await db_session.refresh(user)

    return user


@pytest.mark.asyncio
async def test_get_config(db_session: AsyncSession, test_user: User):
    """Test getting user configuration."""
    service = UserConfigService(db_session)

    config = await service.get_config(test_user.id)

    assert config is not None
    assert config.user_id == test_user.id
    assert config.posts_per_day == 3
    assert config.timezone == "UTC"


@pytest.mark.asyncio
async def test_get_config_not_found(db_session: AsyncSession):
    """Test getting non-existent configuration."""
    service = UserConfigService(db_session)

    with pytest.raises(NotFoundError):
        await service.get_config(99999)


@pytest.mark.asyncio
async def test_update_config(db_session: AsyncSession, test_user: User):
    """Test updating user configuration."""
    service = UserConfigService(db_session)

    update_data = UserConfigUpdate(
        posts_per_day=5,
        timezone="America/New_York",
        topics="AI,Startups,Tech",
        tone="casual",
    )

    config = await service.update_config(test_user.id, update_data)

    assert config.posts_per_day == 5
    assert config.timezone == "America/New_York"
    assert config.topics == "AI,Startups,Tech"
    assert config.tone == "casual"


@pytest.mark.asyncio
async def test_update_config_invalid_hours(db_session: AsyncSession, test_user: User):
    """Test updating with invalid posting hours."""
    service = UserConfigService(db_session)

    update_data = UserConfigUpdate(posting_hours_start=25)

    with pytest.raises(ValidationError):
        await service.update_config(test_user.id, update_data)


@pytest.mark.asyncio
async def test_reset_config(db_session: AsyncSession, test_user: User):
    """Test resetting configuration to defaults."""
    service = UserConfigService(db_session)

    # First update config
    update_data = UserConfigUpdate(
        posts_per_day=10,
        timezone="Europe/London",
    )
    await service.update_config(test_user.id, update_data)

    # Then reset
    config = await service.reset_config(test_user.id)

    assert config.posts_per_day == 3
    assert config.timezone == "UTC"
    assert config.tone == "professional"


@pytest.fixture
async def db_session(db_session_base: AsyncSession):
    """Database session with cleanup."""
    yield db_session_base
    await db_session_base.rollback()
