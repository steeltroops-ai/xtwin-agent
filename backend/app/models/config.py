"""User configuration models."""

from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class UserConfig(Base):
    """User configuration and preferences."""

    __tablename__ = "user_configs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(nullable=False, unique=True, index=True)

    # Posting Schedule
    posts_per_day: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    posting_hours_start: Mapped[int] = mapped_column(Integer, default=9, nullable=False)
    posting_hours_end: Mapped[int] = mapped_column(Integer, default=21, nullable=False)
    timezone: Mapped[str] = mapped_column(String(50), default="UTC", nullable=False)

    # Content Preferences
    topics: Mapped[str] = mapped_column(
        Text,
        default="AI,Machine Learning,Technology",
        nullable=False,
    )
    tone: Mapped[str] = mapped_column(
        String(50),
        default="professional",
        nullable=False,
    )
    include_hashtags: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    include_emojis: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    max_hashtags: Mapped[int] = mapped_column(Integer, default=2, nullable=False)

    # Engagement Settings
    auto_reply_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reply_to_mutuals_only: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    min_follower_count_for_reply: Mapped[int] = mapped_column(Integer, default=100, nullable=False)

    # Safety Settings
    content_review_required: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    avoid_controversial_topics: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Image Selection Preferences (for intelligent-image-selection feature)
    image_preferences: Mapped[dict | None] = mapped_column(JSONB, nullable=True, default=dict)
    character_profiles: Mapped[dict | None] = mapped_column(JSONB, nullable=True, default=dict)

    # Metadata
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="config")

    def __repr__(self) -> str:
        return f"<UserConfig(id={self.id}, user_id={self.user_id})>"
