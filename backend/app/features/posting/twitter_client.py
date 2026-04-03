"""Twitter API client wrapper."""

import structlog
import tweepy

from app.core.exceptions import ExternalServiceError

logger = structlog.get_logger()


class TwitterClient:
    """Twitter API client for posting and interactions."""

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        access_token: str,
        access_token_secret: str,
    ):
        """
        Initialize Twitter client.

        Args:
            api_key: Twitter API key
            api_secret: Twitter API secret
            access_token: Twitter access token
            access_token_secret: Twitter access token secret
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.access_token = access_token
        self.access_token_secret = access_token_secret

        # Initialize Tweepy client
        try:
            self.client = tweepy.Client(
                consumer_key=api_key,
                consumer_secret=api_secret,
                access_token=access_token,
                access_token_secret=access_token_secret,
            )
            logger.info("twitter_client_initialized")
        except Exception as e:
            logger.error("twitter_client_initialization_failed", error=str(e))
            raise ExternalServiceError(f"Failed to initialize Twitter client: {str(e)}")

    async def verify_credentials(self) -> dict:
        """
        Verify Twitter credentials.

        Returns:
            User information

        Raises:
            ExternalServiceError: If verification fails
        """
        try:
            user = self.client.get_me()
            
            if not user.data:
                raise ExternalServiceError("Failed to verify Twitter credentials")

            logger.info(
                "twitter_credentials_verified",
                username=user.data.username,
                user_id=user.data.id,
            )

            return {
                "username": user.data.username,
                "user_id": str(user.data.id),
                "name": user.data.name,
            }

        except tweepy.TweepyException as e:
            logger.error("twitter_verification_failed", error=str(e))
            raise ExternalServiceError(f"Twitter verification failed: {str(e)}")

    async def post_tweet(self, text: str) -> dict:
        """
        Post a tweet.

        Args:
            text: Tweet text

        Returns:
            Tweet information

        Raises:
            ExternalServiceError: If posting fails
        """
        try:
            response = self.client.create_tweet(text=text)
            
            if not response.data:
                raise ExternalServiceError("Failed to post tweet")

            tweet_id = str(response.data["id"])

            logger.info("tweet_posted", tweet_id=tweet_id, length=len(text))

            return {
                "tweet_id": tweet_id,
                "text": text,
            }

        except tweepy.TweepyException as e:
            logger.error("tweet_posting_failed", error=str(e))
            raise ExternalServiceError(f"Tweet posting failed: {str(e)}")

    async def post_reply(self, text: str, reply_to_id: str) -> dict:
        """
        Post a reply to a tweet.

        Args:
            text: Reply text
            reply_to_id: ID of tweet to reply to

        Returns:
            Reply information

        Raises:
            ExternalServiceError: If posting fails
        """
        try:
            response = self.client.create_tweet(
                text=text,
                in_reply_to_tweet_id=reply_to_id,
            )
            
            if not response.data:
                raise ExternalServiceError("Failed to post reply")

            tweet_id = str(response.data["id"])

            logger.info(
                "reply_posted",
                tweet_id=tweet_id,
                reply_to_id=reply_to_id,
            )

            return {
                "tweet_id": tweet_id,
                "text": text,
                "reply_to_id": reply_to_id,
            }

        except tweepy.TweepyException as e:
            logger.error("reply_posting_failed", error=str(e))
            raise ExternalServiceError(f"Reply posting failed: {str(e)}")

    async def delete_tweet(self, tweet_id: str) -> bool:
        """
        Delete a tweet.

        Args:
            tweet_id: Tweet ID

        Returns:
            Success status

        Raises:
            ExternalServiceError: If deletion fails
        """
        try:
            response = self.client.delete_tweet(tweet_id)
            
            logger.info("tweet_deleted", tweet_id=tweet_id)
            
            return response.data.get("deleted", False)

        except tweepy.TweepyException as e:
            logger.error("tweet_deletion_failed", tweet_id=tweet_id, error=str(e))
            raise ExternalServiceError(f"Tweet deletion failed: {str(e)}")

    async def get_tweet(self, tweet_id: str) -> dict:
        """
        Get tweet information.

        Args:
            tweet_id: Tweet ID

        Returns:
            Tweet data

        Raises:
            ExternalServiceError: If retrieval fails
        """
        try:
            response = self.client.get_tweet(
                tweet_id,
                tweet_fields=["created_at", "public_metrics", "author_id"],
            )
            
            if not response.data:
                raise ExternalServiceError(f"Tweet {tweet_id} not found")

            tweet = response.data
            metrics = tweet.public_metrics

            return {
                "tweet_id": str(tweet.id),
                "text": tweet.text,
                "created_at": tweet.created_at,
                "likes": metrics.get("like_count", 0),
                "retweets": metrics.get("retweet_count", 0),
                "replies": metrics.get("reply_count", 0),
                "impressions": metrics.get("impression_count", 0),
            }

        except tweepy.TweepyException as e:
            logger.error("tweet_retrieval_failed", tweet_id=tweet_id, error=str(e))
            raise ExternalServiceError(f"Tweet retrieval failed: {str(e)}")
