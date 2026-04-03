"""User configuration service."""

import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, ValidationError
from app.models import UserConfig
from app.schemas.user import UserConfigUpdate

logger = structlog.get_logger()


class UserConfigService:
    """Service for managing user configuration."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize with database session."""
        self.db = db

    async def get_config(self, user_id: int) -> UserConfig:
        """
        Get user configuration.

        Args:
            user_id: User ID

        Returns:
            User configuration

        Raises:
            NotFoundError: If configuration not found
        """
        result = await self.db.execute(
            select(UserConfig).where(UserConfig.user_id == user_id)
        )
        config = result.scalar_one_or_none()

        if not config:
            raise NotFoundError("User configuration not found")

        return config

    async def update_config(
        self, user_id: int, config_data: UserConfigUpdate
    ) -> UserConfig:
        """
        Update user configuration.

        Args:
            user_id: User ID
            config_data: Configuration update data

        Returns:
            Updated configuration

        Raises:
            NotFoundError: If configuration not found
            ValidationError: If validation fails
        """
        config = await self.get_config(user_id)

        # Validate posting hours
        if config_data.posting_hours_start is not None:
            if config_data.posting_hours_start < 0 or config_data.posting_hours_start > 23:
                raise ValidationError("posting_hours_start must be between 0 and 23")

        if config_data.posting_hours_end is not None:
            if config_data.posting_hours_end < 0 or config_data.posting_hours_end > 23:
                raise ValidationError("posting_hours_end must be between 0 and 23")

        # Update fields
        update_data = config_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(config, field, value)

        await self.db.commit()
        await self.db.refresh(config)

        logger.info("user_config_updated", user_id=user_id, fields=list(update_data.keys()))

        return config

    async def reset_config(self, user_id: int) -> UserConfig:
        """
        Reset user configuration to defaults.

        Args:
            user_id: User ID

        Returns:
            Reset configuration

        Raises:
            NotFoundError: If configuration not found
        """
        config = await self.get_config(user_id)

        # Reset to defaults
        config.posts_per_day = 3
        config.posting_hours_start = 9
        config.posting_hours_end = 21
        config.timezone = "UTC"
        config.topics = "AI,Machine Learning,Technology"
        config.tone = "professional"
        config.include_hashtags = True
        config.include_emojis = False
        config.max_hashtags = 2
        config.auto_reply_enabled = False
        config.reply_to_mutuals_only = True
        config.min_follower_count_for_reply = 100
        config.content_review_required = True
        config.avoid_controversial_topics = True

        await self.db.commit()
        await self.db.refresh(config)

        logger.info("user_config_reset", user_id=user_id)

        return config
