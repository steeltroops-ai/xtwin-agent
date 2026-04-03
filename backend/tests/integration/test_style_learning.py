"""Integration tests for style learning."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.style_learning.service import StyleLearningService
from app.models import User, UserConfig, UserCredentials
from app.schemas.tweet import StyleSampleCreate


@pytest.fixture
async def test_user(db_session: AsyncSession) -> User:
    """Create a test user."""
    user = User(
        email="style_test@example.com",
        username="styletestuser",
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
async def test_add_style_sample(db_session: AsyncSession, test_user: User):
    """Test adding a style sample."""
    service = StyleLearningService(db_session)

    sample_data = StyleSampleCreate(
        content="This is a test tweet about AI and machine learning.",
        source="manual",
    )

    sample = await service.add_style_sample(test_user.id, sample_data)

    assert sample.id is not None
    assert sample.user_id == test_user.id
    assert sample.content == sample_data.content
    assert sample.source == "manual"
    assert sample.embedding is not None
    assert len(sample.embedding) == 1536  # OpenAI embedding dimension


@pytest.mark.asyncio
async def test_add_style_samples_batch(db_session: AsyncSession, test_user: User):
    """Test adding multiple style samples in batch."""
    service = StyleLearningService(db_session)

    samples_data = [
        StyleSampleCreate(
            content=f"Test tweet {i} about technology and innovation.",
            source="manual",
        )
        for i in range(3)
    ]

    samples = await service.add_style_samples_batch(test_user.id, samples_data)

    assert len(samples) == 3
    for sample in samples:
        assert sample.user_id == test_user.id
        assert sample.embedding is not None


@pytest.mark.asyncio
async def test_get_style_samples(db_session: AsyncSession, test_user: User):
    """Test getting style samples."""
    service = StyleLearningService(db_session)

    # Add samples
    for i in range(5):
        sample_data = StyleSampleCreate(
            content=f"Test tweet {i}",
            source="manual",
        )
        await service.add_style_sample(test_user.id, sample_data)

    # Get samples
    samples = await service.get_style_samples(test_user.id, limit=10)

    assert len(samples) == 5


@pytest.mark.asyncio
async def test_find_similar_samples(db_session: AsyncSession, test_user: User):
    """Test finding similar samples."""
    service = StyleLearningService(db_session)

    # Add samples with similar content
    sample_data1 = StyleSampleCreate(
        content="AI and machine learning are transforming technology.",
        source="manual",
    )
    await service.add_style_sample(test_user.id, sample_data1)

    sample_data2 = StyleSampleCreate(
        content="Machine learning and AI are revolutionizing tech.",
        source="manual",
    )
    await service.add_style_sample(test_user.id, sample_data2)

    sample_data3 = StyleSampleCreate(
        content="I love pizza and pasta for dinner.",
        source="manual",
    )
    await service.add_style_sample(test_user.id, sample_data3)

    # Find similar to first sample
    similar = await service.find_similar_samples(
        test_user.id,
        "Artificial intelligence and ML are changing everything.",
        limit=2,
    )

    assert len(similar) > 0
    # First two samples should be more similar than the pizza one
    assert similar[0][1] > 0.7  # High similarity score


@pytest.mark.asyncio
async def test_build_style_profile(db_session: AsyncSession, test_user: User):
    """Test building style profile."""
    service = StyleLearningService(db_session)

    # Add samples
    samples_data = [
        StyleSampleCreate(
            content="AI is transforming the tech industry.",
            source="manual",
        ),
        StyleSampleCreate(
            content="Machine learning enables new possibilities.",
            source="manual",
        ),
        StyleSampleCreate(
            content="Technology innovation drives progress.",
            source="manual",
        ),
    ]

    await service.add_style_samples_batch(test_user.id, samples_data)

    # Build profile
    profile = await service.build_style_profile(test_user.id)

    assert profile["sample_count"] == 3
    assert "common_tones" in profile
    assert "common_topics" in profile
    assert "avg_length" in profile
    assert "style_summary" in profile
    assert profile["avg_length"] > 0


@pytest.mark.asyncio
async def test_build_style_profile_empty(db_session: AsyncSession, test_user: User):
    """Test building style profile with no samples."""
    service = StyleLearningService(db_session)

    profile = await service.build_style_profile(test_user.id)

    assert profile["sample_count"] == 0
    assert profile["common_tones"] == []
    assert profile["common_topics"] == []


@pytest.mark.asyncio
async def test_delete_style_sample(db_session: AsyncSession, test_user: User):
    """Test deleting a style sample."""
    service = StyleLearningService(db_session)

    # Add sample
    sample_data = StyleSampleCreate(
        content="Test tweet to be deleted",
        source="manual",
    )
    sample = await service.add_style_sample(test_user.id, sample_data)

    # Delete sample
    await service.delete_style_sample(test_user.id, sample.id)

    # Verify deleted
    samples = await service.get_style_samples(test_user.id)
    assert len(samples) == 0


@pytest.fixture
async def db_session(db_session_base: AsyncSession):
    """Database session with cleanup."""
    yield db_session_base
    await db_session_base.rollback()
