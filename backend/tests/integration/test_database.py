"""Integration tests for database connection."""

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_context


@pytest.mark.asyncio
async def test_database_connection():
    """Test that database connection works."""
    async with get_db_context() as db:
        result = await db.execute(text("SELECT 1"))
        assert result.scalar() == 1


@pytest.mark.asyncio
async def test_pgvector_extension():
    """Test that pgvector extension is installed."""
    async with get_db_context() as db:
        result = await db.execute(
            text("SELECT * FROM pg_extension WHERE extname = 'vector'")
        )
        extension = result.fetchone()
        assert extension is not None
        assert extension[0] == "vector"


@pytest.mark.asyncio
async def test_create_user():
    """Test creating a user in the database."""
    from app.models import User, UserCredentials, UserConfig

    async with get_db_context() as db:
        # Create user
        user = User(
            email="test@example.com",
            username="testuser",
            full_name="Test User",
        )
        db.add(user)
        await db.flush()

        # Create credentials
        credentials = UserCredentials(
            user_id=user.id,
            password_hash="$2b$12$test_hash",
        )
        db.add(credentials)

        # Create config
        config = UserConfig(
            user_id=user.id,
        )
        db.add(config)

        await db.commit()

        # Verify user was created
        assert user.id is not None
        assert user.email == "test@example.com"
        assert credentials.user_id == user.id
        assert config.user_id == user.id

        # Cleanup
        await db.delete(user)
        await db.commit()
