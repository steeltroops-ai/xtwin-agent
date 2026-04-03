"""Posting automation service."""

from datetime import datetime, timezone

import structlog
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, ValidationError
from app.core.security import decrypt_credential, encrypt_credential
from app.models.tweet import Tweet
from app.models.user import User, UserCredentials

from .schemas import (
    PostNowResponse,
    TwitterConnectionRequest,
    TwitterConnectionStatus,
)
from .twitter_client import TwitterClient

logger = structlog.get_logger()


class PostingService:
    """Service for posting automation."""

    def __init__(self, db: AsyncSession):
        """Initialize service."""
        self.db = db

    async def connect_twitter(
        self, user_id: int, connection_data: TwitterConnectionRequest
    ) -> TwitterConnectionStatus:
        """
        Connect Twitter account.

        Args:
            user_id: User ID
            connection_data: Twitter credentials

        Returns:
            Connection status

        Raises:
            NotFoundError: If user not found
        """
        # Get user
        user_stmt = select(User).where(User.id == user_id)
        user_result = await self.db.execute(user_stmt)
        user = user_result.scalar_one_or_none()

        if not user:
            raise NotFoundError(f"User {user_id} not found")

        # Create Twitter client
        client = TwitterClient(
            api_key=connection_data.api_key,
            api_secret=connection_data.api_secret,
            access_token=connection_data.access_token,
            access_token_secret=connection_data.access_token_secret,
        )

        # Verify credentials
        user_info = await client.verify_credentials()

        # Encrypt and store credentials
        encrypted_api_key = encrypt_credential(connection_data.api_key)
        encrypted_api_secret = encrypt_credential(connection_data.api_secret)
        encrypted_access_token = encrypt_credential(connection_data.access_token)
        encrypted_access_token_secret = encrypt_credential(
            connection_data.access_token_secret
        )

        # Check if credentials already exist
        cred_stmt = select(UserCredentials).where(
            and_(
                UserCredentials.user_id == user_id,
                UserCredentials.platform == "twitter",
            )
        )
        cred_result = await self.db.execute(cred_stmt)
        credentials = cred_result.scalar_one_or_none()

        if credentials:
            # Update existing credentials
            credentials.api_key = encrypted_api_key
            credentials.api_secret = encrypted_api_secret
            credentials.access_token = encrypted_access_token
            credentials.access_token_secret = encrypted_access_token_secret
            credentials.is_active = True
            credentials.last_verified_at = datetime.now(timezone.utc)
        else:
            # Create new credentials
            credentials = UserCredentials(
                user_id=user_id,
                platform="twitter",
                api_key=encrypted_api_key,
                api_secret=encrypted_api_secret,
                access_token=encrypted_access_token,
                access_token_secret=encrypted_access_token_secret,
                is_active=True,
                last_verified_at=datetime.now(timezone.utc),
            )
            self.db.add(credentials)

        await self.db.commit()

        logger.info(
            "twitter_connected",
            user_id=user_id,
            twitter_username=user_info["username"],
        )

        return TwitterConnectionStatus(
            connected=True,
            username=user_info["username"],
            user_id=user_info["user_id"],
            last_checked=datetime.now(timezone.utc),
        )

    async def get_twitter_status(self, user_id: int) -> TwitterConnectionStatus:
        """
        Get Twitter connection status.

        Args:
            user_id: User ID

        Returns:
            Connection status
        """
        # Get credentials
        stmt = select(UserCredentials).where(
            and_(
                UserCredentials.user_id == user_id,
                UserCredentials.platform == "twitter",
                UserCredentials.is_active == True,
            )
        )
        result = await self.db.execute(stmt)
        credentials = result.scalar_one_or_none()

        if not credentials:
            return TwitterConnectionStatus(
                connected=False,
                username=None,
                user_id=None,
                last_checked=None,
            )

        # Try to verify credentials
        try:
            client = await self._get_twitter_client(user_id)
            user_info = await client.verify_credentials()

            return TwitterConnectionStatus(
                connected=True,
                username=user_info["username"],
                user_id=user_info["user_id"],
                last_checked=datetime.now(timezone.utc),
            )

        except Exception as e:
            logger.error("twitter_verification_failed", user_id=user_id, error=str(e))
            return TwitterConnectionStatus(
                connected=False,
                username=None,
                user_id=None,
                last_checked=credentials.last_verified_at,
            )

    async def post_now(self, user_id: int, tweet_id: int) -> PostNowResponse:
        """
        Post tweet immediately.

        Args:
            user_id: User ID
            tweet_id: Tweet ID

        Returns:
            Post response

        Raises:
            NotFoundError: If tweet not found
            ValidationError: If tweet not approved
        """
        # Get tweet
        tweet_stmt = select(Tweet).where(
            and_(
                Tweet.id == tweet_id,
                Tweet.user_id == user_id,
            )
        )
        tweet_result = await self.db.execute(tweet_stmt)
        tweet = tweet_result.scalar_one_or_none()

        if not tweet:
            raise NotFoundError(f"Tweet {tweet_id} not found")

        if tweet.status != "approved":
            raise ValidationError("Tweet must be approved before posting")

        if tweet.posted_at:
            raise ValidationError("Tweet already posted")

        # Get Twitter client
        client = await self._get_twitter_client(user_id)

        try:
            # Post tweet
            result = await client.post_tweet(tweet.content)

            # Update tweet
            tweet.status = "posted"
            tweet.posted_at = datetime.now(timezone.utc)
            tweet.twitter_id = result["tweet_id"]

            await self.db.commit()

            logger.info(
                "tweet_posted",
                user_id=user_id,
                tweet_id=tweet_id,
                twitter_id=result["tweet_id"],
            )

            return PostNowResponse(
                success=True,
                twitter_id=result["tweet_id"],
                error_message=None,
                posted_at=tweet.posted_at,
            )

        except Exception as e:
            logger.error(
                "tweet_posting_failed",
                user_id=user_id,
                tweet_id=tweet_id,
                error=str(e),
            )

            # Update tweet status
            tweet.status = "failed"
            await self.db.commit()

            return PostNowResponse(
                success=False,
                twitter_id=None,
                error_message=str(e),
                posted_at=None,
            )

    async def disconnect_twitter(self, user_id: int) -> bool:
        """
        Disconnect Twitter account.

        Args:
            user_id: User ID

        Returns:
            Success status
        """
        # Get credentials
        stmt = select(UserCredentials).where(
            and_(
                UserCredentials.user_id == user_id,
                UserCredentials.platform == "twitter",
            )
        )
        result = await self.db.execute(stmt)
        credentials = result.scalar_one_or_none()

        if credentials:
            credentials.is_active = False
            await self.db.commit()

            logger.info("twitter_disconnected", user_id=user_id)

        return True

    async def _get_twitter_client(self, user_id: int) -> TwitterClient:
        """
        Get Twitter client for user.

        Args:
            user_id: User ID

        Returns:
            Twitter client

        Raises:
            ValidationError: If credentials not found
        """
        # Get credentials
        stmt = select(UserCredentials).where(
            and_(
                UserCredentials.user_id == user_id,
                UserCredentials.platform == "twitter",
                UserCredentials.is_active == True,
            )
        )
        result = await self.db.execute(stmt)
        credentials = result.scalar_one_or_none()

        if not credentials:
            raise ValidationError("Twitter not connected")

        # Decrypt credentials
        api_key = decrypt_credential(credentials.api_key)
        api_secret = decrypt_credential(credentials.api_secret)
        access_token = decrypt_credential(credentials.access_token)
        access_token_secret = decrypt_credential(credentials.access_token_secret)

        # Create client
        return TwitterClient(
            api_key=api_key,
            api_secret=api_secret,
            access_token=access_token,
            access_token_secret=access_token_secret,
        )
