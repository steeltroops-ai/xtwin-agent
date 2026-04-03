"""Trend monitoring models."""

from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class Trend(Base):
    """Trending topic from various sources."""

    __tablename__ = "trends"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    
    # Trend identification
    topic: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    source: Mapped[str] = mapped_column(String(50), nullable=False)  # twitter, reddit, hackernews
    
    # Trend data
    description: Mapped[str | None] = mapped_column(Text)
    url: Mapped[str | None] = mapped_column(Text)
    
    # Metrics
    volume: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # Mentions/posts
    velocity: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)  # Growth rate
    
    # Relevance scoring
    global_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    
    # Categorization
    category: Mapped[str | None] = mapped_column(String(100))
    tags: Mapped[str | None] = mapped_column(Text)  # Comma-separated
    
    # Status
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    
    # Timestamps
    first_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    last_updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    # Relationships
    user_scores: Mapped[list["UserTrendScore"]] = relationship(
        "UserTrendScore",
        back_populates="trend",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Trend(id={self.id}, topic={self.topic}, source={self.source})>"


class UserTrendScore(Base):
    """User-specific relevance score for trends."""

    __tablename__ = "user_trend_scores"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    trend_id: Mapped[int] = mapped_column(ForeignKey("trends.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Personalized scoring
    relevance_score: Mapped[float] = mapped_column(Float, nullable=False)
    interest_match: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    
    # User interaction
    is_dismissed: Mapped[bool] = mapped_column(default=False, nullable=False)
    is_bookmarked: Mapped[bool] = mapped_column(default=False, nullable=False)
    content_generated: Mapped[bool] = mapped_column(default=False, nullable=False)
    
    # Timestamps
    scored_at: Mapped[datetime] = mapped_column(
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
    user: Mapped["User"] = relationship("User", back_populates="trend_scores")
    trend: Mapped["Trend"] = relationship("Trend", back_populates="user_scores")

    def __repr__(self) -> str:
        return f"<UserTrendScore(user_id={self.user_id}, trend_id={self.trend_id}, score={self.relevance_score})>"


class Interaction(Base):
    """User interactions with tweets (for reply automation)."""

    __tablename__ = "interactions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Twitter user info
    twitter_user_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    twitter_username: Mapped[str] = mapped_column(String(100), nullable=False)
    
    # Interaction details
    interaction_type: Mapped[str] = mapped_column(String(50), nullable=False)  # mention, reply, like, retweet
    tweet_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    tweet_content: Mapped[str | None] = mapped_column(Text)
    
    # Response
    response_status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        nullable=False,
    )  # pending, approved, posted, ignored
    response_content: Mapped[str | None] = mapped_column(Text)
    response_tweet_id: Mapped[str | None] = mapped_column(String(100))
    
    # Sentiment analysis
    sentiment: Mapped[str | None] = mapped_column(String(20))  # positive, neutral, negative
    sentiment_score: Mapped[float | None] = mapped_column(Float)
    
    # Timestamps
    interaction_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    responded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="interactions")

    def __repr__(self) -> str:
        return f"<Interaction(id={self.id}, type={self.interaction_type}, status={self.response_status})>"


class Mutual(Base):
    """Mutual followers for reply prioritization."""

    __tablename__ = "mutuals"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Twitter user info
    twitter_user_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    twitter_username: Mapped[str] = mapped_column(String(100), nullable=False)
    twitter_display_name: Mapped[str | None] = mapped_column(String(255))
    
    # Follower metrics
    follower_count: Mapped[int | None] = mapped_column(Integer)
    following_count: Mapped[int | None] = mapped_column(Integer)
    
    # Engagement tracking
    interaction_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_interaction_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    
    # Status
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    
    # Timestamps
    mutual_since: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    last_checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="mutuals")

    def __repr__(self) -> str:
        return f"<Mutual(id={self.id}, twitter_username={self.twitter_username})>"
