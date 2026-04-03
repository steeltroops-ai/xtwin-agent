"""Integration tests for tweets."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, ValidationError
from app.features.tweets.service import TweetService
from app.models import User, UserConfig, UserCredentials
from app.schemas.tweet import TweetCreate, TweetUpdate


@pytest.fixture
async def test_user(db_session: AsyncSession) -> User:
    """Create a test user."""
    user = User(
        email="tweet_test@example.com",
        username="tweettestuser",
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
async def test_create_tweet(db_session: AsyncSession, test_user: User):
    """Test creating a tweet."""
    service = TweetService(db_session)

    tweet_data = TweetCreate(
        content="This is a test tweet about AI and technology.",
        tone="professional",
        topics="AI,Technology",
        model_used="gpt-4",
    )

    tweet = await service.create_tweet(test_user.id, tweet_data)

    assert tweet.id is not None
    assert tweet.user_id == test_user.id
    assert tweet.content == "This is a test tweet about AI and technology."
    assert tweet.status == "draft"
    assert tweet.model_used == "gpt-4"


@pytest.mark.asyncio
async def test_create_tweet_too_long(db_session: AsyncSession, test_user: User):
    """Test creating a tweet that's too long."""
    service = TweetService(db_session)

    tweet_data = TweetCreate(
        content="x" * 281,  # Too long
        tone="professional",
        topics="AI",
    )

    with pytest.raises(ValidationError):
        await service.create_tweet(test_user.id, tweet_data)


@pytest.mark.asyncio
async def test_get_tweet(db_session: AsyncSession, test_user: User):
    """Test getting a tweet."""
    service = TweetService(db_session)

    # Create tweet
    tweet_data = TweetCreate(
        content="Test tweet",
        tone="casual",
        topics="Tech",
    )
    created_tweet = await service.create_tweet(test_user.id, tweet_data)

    # Get tweet
    tweet = await service.get_tweet(created_tweet.id, test_user.id)

    assert tweet.id == created_tweet.id
    assert tweet.content == "Test tweet"


@pytest.mark.asyncio
async def test_get_tweet_not_found(db_session: AsyncSession, test_user: User):
    """Test getting non-existent tweet."""
    service = TweetService(db_session)

    with pytest.raises(NotFoundError):
        await service.get_tweet(99999, test_user.id)


@pytest.mark.asyncio
async def test_list_tweets(db_session: AsyncSession, test_user: User):
    """Test listing tweets."""
    service = TweetService(db_session)

    # Create multiple tweets
    for i in range(3):
        tweet_data = TweetCreate(
            content=f"Test tweet {i}",
            tone="professional",
            topics="AI",
        )
        await service.create_tweet(test_user.id, tweet_data)

    # List tweets
    tweets = await service.list_tweets(test_user.id)

    assert len(tweets) == 3


@pytest.mark.asyncio
async def test_list_tweets_with_status_filter(db_session: AsyncSession, test_user: User):
    """Test listing tweets with status filter."""
    service = TweetService(db_session)

    # Create tweets with different statuses
    tweet_data = TweetCreate(
        content="Draft tweet",
        tone="professional",
        topics="AI",
    )
    draft_tweet = await service.create_tweet(test_user.id, tweet_data)

    # Approve one
    await service.approve_tweet(draft_tweet.id, test_user.id)

    # Create another draft
    await service.create_tweet(test_user.id, tweet_data)

    # List only drafts
    drafts = await service.list_tweets(test_user.id, status="draft")
    assert len(drafts) == 1

    # List only approved
    approved = await service.list_tweets(test_user.id, status="approved")
    assert len(approved) == 1


@pytest.mark.asyncio
async def test_update_tweet(db_session: AsyncSession, test_user: User):
    """Test updating a tweet."""
    service = TweetService(db_session)

    # Create tweet
    tweet_data = TweetCreate(
        content="Original content",
        tone="professional",
        topics="AI",
    )
    tweet = await service.create_tweet(test_user.id, tweet_data)

    # Update tweet
    update_data = TweetUpdate(
        content="Updated content",
        tone="casual",
    )
    updated_tweet = await service.update_tweet(tweet.id, test_user.id, update_data)

    assert updated_tweet.content == "Updated content"
    assert updated_tweet.tone == "casual"


@pytest.mark.asyncio
async def test_delete_tweet(db_session: AsyncSession, test_user: User):
    """Test deleting a tweet."""
    service = TweetService(db_session)

    # Create tweet
    tweet_data = TweetCreate(
        content="To be deleted",
        tone="professional",
        topics="AI",
    )
    tweet = await service.create_tweet(test_user.id, tweet_data)

    # Delete tweet
    await service.delete_tweet(tweet.id, test_user.id)

    # Verify deleted
    with pytest.raises(NotFoundError):
        await service.get_tweet(tweet.id, test_user.id)


@pytest.mark.asyncio
async def test_approve_tweet(db_session: AsyncSession, test_user: User):
    """Test approving a tweet."""
    service = TweetService(db_session)

    # Create tweet
    tweet_data = TweetCreate(
        content="To be approved",
        tone="professional",
        topics="AI",
    )
    tweet = await service.create_tweet(test_user.id, tweet_data)

    assert tweet.status == "draft"

    # Approve tweet
    approved_tweet = await service.approve_tweet(tweet.id, test_user.id)

    assert approved_tweet.status == "approved"


@pytest.mark.asyncio
async def test_approve_non_draft_tweet(db_session: AsyncSession, test_user: User):
    """Test approving a non-draft tweet."""
    service = TweetService(db_session)

    # Create and approve tweet
    tweet_data = TweetCreate(
        content="Already approved",
        tone="professional",
        topics="AI",
    )
    tweet = await service.create_tweet(test_user.id, tweet_data)
    await service.approve_tweet(tweet.id, test_user.id)

    # Try to approve again
    with pytest.raises(ValidationError):
        await service.approve_tweet(tweet.id, test_user.id)


@pytest.mark.asyncio
async def test_get_stats(db_session: AsyncSession, test_user: User):
    """Test getting tweet statistics."""
    service = TweetService(db_session)

    # Create tweets with different statuses
    tweet_data = TweetCreate(
        content="Test tweet",
        tone="professional",
        topics="AI",
    )

    # Create 2 drafts
    await service.create_tweet(test_user.id, tweet_data)
    tweet2 = await service.create_tweet(test_user.id, tweet_data)

    # Approve one
    await service.approve_tweet(tweet2.id, test_user.id)

    # Get stats
    stats = await service.get_stats(test_user.id)

    assert stats["total"] == 2
    assert stats["draft"] == 1
    assert stats["approved"] == 1
    assert stats["posted"] == 0


@pytest.fixture
async def db_session(db_session_base: AsyncSession):
    """Database session with cleanup."""
    yield db_session_base
    await db_session_base.rollback()
