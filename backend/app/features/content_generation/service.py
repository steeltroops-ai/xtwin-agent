"""Content generation service using Cerebras and style learning."""

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ContentGenerationError, ValidationError
from app.core.llm import cerebras_client
from app.features.style_learning.service import StyleLearningService
from app.features.tweets.service import TweetService
from app.models import Tweet, UserConfig
from app.schemas.tweet import TweetCreate

logger = structlog.get_logger()


class ContentGenerationService:
    """Service for generating content using Cerebras and user's style."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize with database session."""
        self.db = db
        self.style_service = StyleLearningService(db)
        self.tweet_service = TweetService(db)

    async def generate_tweet(
        self,
        user_id: int,
        topic: str | None = None,
        tone: str | None = None,
        use_style: bool = True,
    ) -> Tweet:
        """
        Generate a tweet using Cerebras.

        Args:
            user_id: User ID
            topic: Topic to write about (optional)
            tone: Desired tone (optional)
            use_style: Whether to use learned style

        Returns:
            Generated tweet

        Raises:
            ContentGenerationError: If generation fails
        """
        # Get user config
        from sqlalchemy import select

        result = await self.db.execute(
            select(UserConfig).where(UserConfig.user_id == user_id)
        )
        config = result.scalar_one_or_none()

        if not config:
            raise ValidationError("User configuration not found")

        # Build generation prompt
        system_prompt = await self._build_system_prompt(user_id, config, use_style)
        user_prompt = await self._build_user_prompt(topic, tone, config)

        # Generate content using Cerebras
        try:
            content = await cerebras_client.generate(
                prompt=user_prompt,
                system_prompt=system_prompt,
                temperature=config.tone == "creative" and 0.8 or 0.7,
                max_tokens=280,
            )

            # Clean up content
            content = content.strip()
            if len(content) > 280:
                content = content[:277] + "..."

            # Create tweet
            tweet_data = TweetCreate(
                content=content,
                tone=tone or config.tone,
                topics=topic or config.topics,
                generation_prompt=user_prompt,
                model_used="cerebras-llama3.1",
            )

            tweet = await self.tweet_service.create_tweet(user_id, tweet_data)

            logger.info(
                "tweet_generated",
                user_id=user_id,
                tweet_id=tweet.id,
                topic=topic,
                use_style=use_style,
            )

            return tweet

        except Exception as e:
            logger.error("tweet_generation_failed", error=str(e), user_id=user_id)
            raise ContentGenerationError(f"Failed to generate tweet: {str(e)}") from e

    async def generate_tweets_batch(
        self,
        user_id: int,
        count: int = 3,
        topics: list[str] | None = None,
        use_style: bool = True,
    ) -> list[Tweet]:
        """
        Generate multiple tweets in batch.

        Args:
            user_id: User ID
            count: Number of tweets to generate
            topics: List of topics (optional)
            use_style: Whether to use learned style

        Returns:
            List of generated tweets
        """
        tweets = []

        for i in range(count):
            topic = topics[i] if topics and i < len(topics) else None
            tweet = await self.generate_tweet(user_id, topic=topic, use_style=use_style)
            tweets.append(tweet)

        logger.info(
            "tweets_batch_generated", user_id=user_id, count=len(tweets)
        )

        return tweets

    async def generate_reply(
        self,
        user_id: int,
        original_tweet: str,
        context: str | None = None,
    ) -> str:
        """
        Generate a reply to a tweet.

        Args:
            user_id: User ID
            original_tweet: Original tweet to reply to
            context: Additional context (optional)

        Returns:
            Generated reply text

        Raises:
            ContentGenerationError: If generation fails
        """
        # Get user config
        from sqlalchemy import select

        result = await self.db.execute(
            select(UserConfig).where(UserConfig.user_id == user_id)
        )
        config = result.scalar_one_or_none()

        if not config:
            raise ValidationError("User configuration not found")

        # Build system prompt
        system_prompt = await self._build_system_prompt(user_id, config, use_style=True)
        system_prompt += "\n\nYou are writing a reply to someone's tweet. Be respectful, engaging, and add value to the conversation."

        # Build user prompt
        user_prompt = f"Original tweet: {original_tweet}\n\n"
        if context:
            user_prompt += f"Context: {context}\n\n"
        user_prompt += "Write a thoughtful reply (max 280 characters):"

        try:
            reply = await cerebras_client.generate(
                prompt=user_prompt,
                system_prompt=system_prompt,
                temperature=0.7,
                max_tokens=280,
            )

            reply = reply.strip()
            if len(reply) > 280:
                reply = reply[:277] + "..."

            logger.info("reply_generated", user_id=user_id)

            return reply

        except Exception as e:
            logger.error("reply_generation_failed", error=str(e), user_id=user_id)
            raise ContentGenerationError(f"Failed to generate reply: {str(e)}") from e

    async def improve_tweet(
        self,
        user_id: int,
        original_content: str,
        improvement_type: str = "general",
    ) -> str:
        """
        Improve an existing tweet.

        Args:
            user_id: User ID
            original_content: Original tweet content
            improvement_type: Type of improvement (general, clarity, engagement)

        Returns:
            Improved tweet content

        Raises:
            ContentGenerationError: If improvement fails
        """
        improvement_prompts = {
            "general": "Improve this tweet to make it more engaging and clear:",
            "clarity": "Rewrite this tweet to be clearer and more concise:",
            "engagement": "Rewrite this tweet to be more engaging and likely to get interactions:",
        }

        system_prompt = """You are a professional social media editor. Improve the given tweet while:
- Keeping it under 280 characters
- Maintaining the core message
- Making it more engaging
- Using clear, concise language"""

        user_prompt = f"{improvement_prompts.get(improvement_type, improvement_prompts['general'])}\n\n{original_content}"

        try:
            improved = await cerebras_client.generate(
                prompt=user_prompt,
                system_prompt=system_prompt,
                temperature=0.7,
                max_tokens=280,
            )

            improved = improved.strip()
            if len(improved) > 280:
                improved = improved[:277] + "..."

            logger.info(
                "tweet_improved",
                user_id=user_id,
                improvement_type=improvement_type,
            )

            return improved

        except Exception as e:
            logger.error("tweet_improvement_failed", error=str(e), user_id=user_id)
            raise ContentGenerationError(f"Failed to improve tweet: {str(e)}") from e

    async def _build_system_prompt(
        self, user_id: int, config: UserConfig, use_style: bool
    ) -> str:
        """
        Build system prompt for generation.

        Args:
            user_id: User ID
            config: User configuration
            use_style: Whether to include style information

        Returns:
            System prompt
        """
        prompt = "You are a professional social media content creator. "

        if use_style:
            # Get style profile
            profile = await self.style_service.build_style_profile(user_id)

            if profile["sample_count"] > 0:
                prompt += f"\n\nUser's writing style:\n{profile['style_summary']}\n"

                if profile["common_tones"]:
                    tones = ", ".join([t["tone"] for t in profile["common_tones"][:3]])
                    prompt += f"Common tones: {tones}\n"

                if profile["common_topics"]:
                    topics = ", ".join([t["topic"] for t in profile["common_topics"][:5]])
                    prompt += f"Common topics: {topics}\n"

        # Add configuration preferences
        prompt += f"\n\nPreferences:"
        prompt += f"\n- Tone: {config.tone}"
        prompt += f"\n- Topics: {config.topics}"
        prompt += f"\n- Include hashtags: {config.include_hashtags}"
        prompt += f"\n- Max hashtags: {config.max_hashtags}"

        if config.avoid_controversial_topics:
            prompt += "\n- Avoid controversial topics"

        prompt += "\n\nWrite engaging tweets that match this style and preferences. Keep tweets under 280 characters."

        return prompt

    async def _build_user_prompt(
        self, topic: str | None, tone: str | None, config: UserConfig
    ) -> str:
        """
        Build user prompt for generation.

        Args:
            topic: Topic to write about
            tone: Desired tone
            config: User configuration

        Returns:
            User prompt
        """
        prompt = "Write a tweet"

        if topic:
            prompt += f" about {topic}"
        else:
            # Use configured topics
            topics_list = [t.strip() for t in config.topics.split(",")]
            if topics_list:
                prompt += f" about one of these topics: {', '.join(topics_list[:3])}"

        if tone:
            prompt += f" in a {tone} tone"

        if config.include_hashtags:
            prompt += f". Include up to {config.max_hashtags} relevant hashtags"

        prompt += "."

        return prompt

    async def generate_thread(
        self,
        user_id: int,
        topic: str,
        num_tweets: int = 3,
    ) -> list[str]:
        """
        Generate a Twitter thread.

        Args:
            user_id: User ID
            topic: Thread topic
            num_tweets: Number of tweets in thread

        Returns:
            List of tweet contents

        Raises:
            ContentGenerationError: If generation fails
        """
        # Get user config
        from sqlalchemy import select

        result = await self.db.execute(
            select(UserConfig).where(UserConfig.user_id == user_id)
        )
        config = result.scalar_one_or_none()

        if not config:
            raise ValidationError("User configuration not found")

        system_prompt = await self._build_system_prompt(user_id, config, use_style=True)
        system_prompt += f"\n\nYou are creating a Twitter thread with {num_tweets} tweets. Each tweet should flow naturally to the next."

        user_prompt = f"Create a {num_tweets}-tweet thread about: {topic}\n\nProvide each tweet on a new line, numbered 1-{num_tweets}."

        try:
            response = await cerebras_client.generate(
                prompt=user_prompt,
                system_prompt=system_prompt,
                temperature=0.7,
                max_tokens=num_tweets * 300,
            )

            # Parse thread tweets
            lines = response.strip().split("\n")
            tweets = []

            for line in lines:
                # Remove numbering and clean up
                line = line.strip()
                if line and len(line) > 3:
                    # Remove common prefixes like "1.", "1)", "Tweet 1:"
                    import re

                    line = re.sub(r"^\d+[\.\)]\s*", "", line)
                    line = re.sub(r"^Tweet\s+\d+:\s*", "", line, flags=re.IGNORECASE)

                    if len(line) <= 280:
                        tweets.append(line)

            # Ensure we have the right number of tweets
            if len(tweets) < num_tweets:
                logger.warning(
                    "thread_generation_incomplete",
                    expected=num_tweets,
                    got=len(tweets),
                )

            logger.info("thread_generated", user_id=user_id, tweet_count=len(tweets))

            return tweets[:num_tweets]

        except Exception as e:
            logger.error("thread_generation_failed", error=str(e), user_id=user_id)
            raise ContentGenerationError(f"Failed to generate thread: {str(e)}") from e
