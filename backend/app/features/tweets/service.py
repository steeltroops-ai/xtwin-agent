"""Tweet service."""

import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, ValidationError
from app.models import Tweet
from app.schemas.tweet import TweetCreate, TweetUpdate
from app.utils.validators import validate_tweet_content

logger = structlog.get_logger()


class TweetService:
    """Service for managing tweets."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize with database session."""
        self.db = db

    async def create_tweet(self, user_id: int, tweet_data: TweetCreate) -> Tweet:
        """
        Create a new tweet.

        Args:
            user_id: User ID
            tweet_data: Tweet creation data

        Returns:
            Created tweet

        Raises:
            ValidationError: If validation fails
        """
        # Validate content
        validate_tweet_content(tweet_data.content)

        tweet = Tweet(
            user_id=user_id,
            content=tweet_data.content,
            tone=tweet_data.tone,
            topics=tweet_data.topics,
            generation_prompt=tweet_data.generation_prompt,
            model_used=tweet_data.model_used,
            status="draft",
        )

        self.db.add(tweet)
        await self.db.commit()
        await self.db.refresh(tweet)

        logger.info("tweet_created", tweet_id=tweet.id, user_id=user_id)

        return tweet

    async def get_tweet(self, tweet_id: int, user_id: int) -> Tweet:
        """
        Get a tweet by ID.

        Args:
            tweet_id: Tweet ID
            user_id: User ID (for ownership check)

        Returns:
            Tweet

        Raises:
            NotFoundError: If tweet not found or not owned by user
        """
        result = await self.db.execute(
            select(Tweet).where(Tweet.id == tweet_id, Tweet.user_id == user_id)
        )
        tweet = result.scalar_one_or_none()

        if not tweet:
            raise NotFoundError("Tweet not found")

        return tweet

    async def list_tweets(
        self,
        user_id: int,
        status: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Tweet]:
        """
        List user's tweets.

        Args:
            user_id: User ID
            status: Filter by status (optional)
            limit: Maximum number of tweets to return
            offset: Number of tweets to skip

        Returns:
            List of tweets
        """
        query = select(Tweet).where(Tweet.user_id == user_id)

        if status:
            query = query.where(Tweet.status == status)

        query = query.order_by(Tweet.created_at.desc()).limit(limit).offset(offset)

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def update_tweet(
        self, tweet_id: int, user_id: int, tweet_data: TweetUpdate
    ) -> Tweet:
        """
        Update a tweet.

        Args:
            tweet_id: Tweet ID
            user_id: User ID (for ownership check)
            tweet_data: Tweet update data

        Returns:
            Updated tweet

        Raises:
            NotFoundError: If tweet not found
            ValidationError: If validation fails
        """
        tweet = await self.get_tweet(tweet_id, user_id)

        # Validate content if provided
        if tweet_data.content:
            validate_tweet_content(tweet_data.content)

        # Update fields
        update_data = tweet_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(tweet, field, value)

        await self.db.commit()
        await self.db.refresh(tweet)

        logger.info("tweet_updated", tweet_id=tweet_id, user_id=user_id)

        return tweet

    async def delete_tweet(self, tweet_id: int, user_id: int) -> None:
        """
        Delete a tweet.

        Args:
            tweet_id: Tweet ID
            user_id: User ID (for ownership check)

        Raises:
            NotFoundError: If tweet not found
        """
        tweet = await self.get_tweet(tweet_id, user_id)

        await self.db.delete(tweet)
        await self.db.commit()

        logger.info("tweet_deleted", tweet_id=tweet_id, user_id=user_id)

    async def approve_tweet(self, tweet_id: int, user_id: int) -> Tweet:
        """
        Approve a tweet for posting.

        Args:
            tweet_id: Tweet ID
            user_id: User ID (for ownership check)

        Returns:
            Approved tweet

        Raises:
            NotFoundError: If tweet not found
            ValidationError: If tweet is not in draft status
        """
        tweet = await self.get_tweet(tweet_id, user_id)

        if tweet.status != "draft":
            raise ValidationError("Only draft tweets can be approved")

        tweet.status = "approved"
        await self.db.commit()
        await self.db.refresh(tweet)

        logger.info("tweet_approved", tweet_id=tweet_id, user_id=user_id)

        return tweet

    async def get_stats(self, user_id: int) -> dict:
        """
        Get tweet statistics for user.

        Args:
            user_id: User ID

        Returns:
            Statistics dictionary
        """
        # Count tweets by status
        result = await self.db.execute(
            select(Tweet).where(Tweet.user_id == user_id)
        )
        tweets = list(result.scalars().all())

        stats = {
            "total": len(tweets),
            "draft": sum(1 for t in tweets if t.status == "draft"),
            "approved": sum(1 for t in tweets if t.status == "approved"),
            "posted": sum(1 for t in tweets if t.status == "posted"),
            "failed": sum(1 for t in tweets if t.status == "failed"),
            "total_likes": sum(t.likes_count for t in tweets),
            "total_retweets": sum(t.retweets_count for t in tweets),
            "total_replies": sum(t.replies_count for t in tweets),
            "total_impressions": sum(t.impressions_count for t in tweets),
        }

        return stats
