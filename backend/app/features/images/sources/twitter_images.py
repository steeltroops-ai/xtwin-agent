"""Twitter image extraction source."""

from typing import Any

import structlog

from app.core.exceptions import ExternalServiceError

from .base import ImageSource

logger = structlog.get_logger()


class TwitterImageSource(ImageSource):
    """
    Extract images from Twitter/X tweets.
    Useful for trending content and viral images.
    """

    def __init__(self, twitter_client):
        """
        Initialize Twitter image source.

        Args:
            twitter_client: Tweepy client instance
        """
        super().__init__(None)
        self.twitter_client = twitter_client

    async def search(
        self,
        query: str,
        per_page: int = 10,
        page: int = 1,
        orientation: str | None = None,
    ) -> dict[str, Any]:
        """
        Search for tweets with images.

        Args:
            query: Search query
            per_page: Results per page
            page: Page number
            orientation: Image orientation (not used)

        Returns:
            Search results with images from tweets

        Raises:
            ExternalServiceError: If API call fails
        """
        try:
            # Build search query with image filter
            search_query = f"{query} has:images -is:retweet"

            # Search tweets
            tweets = self.twitter_client.search_recent_tweets(
                query=search_query,
                max_results=min(per_page, 100),
                expansions=["attachments.media_keys", "author_id"],
                media_fields=["url", "preview_image_url", "type", "width", "height"],
                tweet_fields=["created_at", "public_metrics"],
            )

            if not tweets.data:
                return {
                    "images": [],
                    "total": 0,
                    "page": page,
                    "per_page": per_page,
                    "source": "twitter",
                }

            # Build media lookup
            media_lookup = {}
            if tweets.includes and "media" in tweets.includes:
                for media in tweets.includes["media"]:
                    media_lookup[media.media_key] = media

            # Extract images
            images = []
            for tweet in tweets.data:
                if not hasattr(tweet, "attachments") or not tweet.attachments:
                    continue

                for media_key in tweet.attachments.get("media_keys", []):
                    media = media_lookup.get(media_key)
                    if not media or media.type != "photo":
                        continue

                    images.append(
                        self._build_image_response(
                            image_id=f"twitter_{tweet.id}_{media_key}",
                            url=media.url,
                            width=media.width or 0,
                            height=media.height or 0,
                            format="jpg",
                            source_url=f"https://twitter.com/i/status/{tweet.id}",
                            description=tweet.text[:200],
                            tags=[query],
                            thumbnail_url=media.url,
                        )
                    )

            logger.info(
                "twitter_image_search_success",
                query=query,
                results=len(images),
            )

            return {
                "images": images,
                "total": len(images),
                "page": page,
                "per_page": per_page,
                "source": "twitter",
            }

        except Exception as e:
            logger.error("twitter_image_search_error", error=str(e))
            raise ExternalServiceError(f"Twitter image search failed: {str(e)}")

    async def get_image(self, image_id: str) -> dict[str, Any]:
        """
        Get specific image from tweet.

        Args:
            image_id: Image ID (format: twitter_{tweet_id}_{media_key})

        Returns:
            Image details

        Raises:
            ExternalServiceError: If retrieval fails
        """
        try:
            # Parse image ID
            parts = image_id.split("_")
            if len(parts) < 2 or parts[0] != "twitter":
                raise ExternalServiceError("Invalid Twitter image ID format")

            tweet_id = parts[1]

            # Get tweet
            tweet = self.twitter_client.get_tweet(
                tweet_id,
                expansions=["attachments.media_keys"],
                media_fields=["url", "type", "width", "height"],
            )

            if not tweet.data:
                raise ExternalServiceError(f"Tweet {tweet_id} not found")

            # Find media
            if not hasattr(tweet.data, "attachments"):
                raise ExternalServiceError("Tweet has no media")

            media_lookup = {}
            if tweet.includes and "media" in tweet.includes:
                for media in tweet.includes["media"]:
                    media_lookup[media.media_key] = media

            # Get first photo
            for media_key in tweet.data.attachments.get("media_keys", []):
                media = media_lookup.get(media_key)
                if media and media.type == "photo":
                    return self._build_image_response(
                        image_id=image_id,
                        url=media.url,
                        width=media.width or 0,
                        height=media.height or 0,
                        format="jpg",
                        source_url=f"https://twitter.com/i/status/{tweet_id}",
                        description=tweet.data.text[:200],
                        thumbnail_url=media.url,
                    )

            raise ExternalServiceError("No photo found in tweet")

        except Exception as e:
            logger.error("twitter_get_image_error", image_id=image_id, error=str(e))
            raise ExternalServiceError(f"Twitter get image failed: {str(e)}")

    async def search_trending_images(
        self,
        hashtag: str | None = None,
        per_page: int = 10,
    ) -> dict[str, Any]:
        """
        Search for trending images on Twitter.

        Args:
            hashtag: Hashtag to search (without #)
            per_page: Results per page

        Returns:
            Trending images
        """
        query = f"#{hashtag}" if hashtag else "trending"
        return await self.search(query=query, per_page=per_page)
