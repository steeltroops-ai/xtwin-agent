"""Tweet and style sample models."""

from datetime import datetime, timezone
from typing import TYPE_CHECKING

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.image import TweetImage
    from app.models.user import User


class Tweet(Base):
    """Generated or posted tweet."""

    __tablename__ = "tweets"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Content
    content: Mapped[str] = mapped_column(Text, nullable=False)
    tone: Mapped[str] = mapped_column(String(50), nullable=False)
    topics: Mapped[str] = mapped_column(Text, nullable=False)  # Comma-separated
    
    # Generation metadata
    generation_prompt: Mapped[str | None] = mapped_column(Text)
    model_used: Mapped[str | None] = mapped_column(String(100))
    
    # Posting status
    status: Mapped[str] = mapped_column(
        String(20),
        default="draft",
        nullable=False,
    )  # draft, approved, posted, failed
    
    # Twitter metadata
    twitter_id: Mapped[str | None] = mapped_column(String(100), unique=True, index=True)
    posted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    
    # Engagement metrics
    likes_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    retweets_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    replies_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    impressions_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Quality score
    quality_score: Mapped[float | None] = mapped_column(Float)
    
    # Timestamps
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
    user: Mapped["User"] = relationship("User", back_populates="tweets")
    tweet_images: Mapped[list["TweetImage"]] = relationship(
        "TweetImage",
        back_populates="tweet",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Tweet(id={self.id}, user_id={self.user_id}, status={self.status})>"


class StyleSample(Base):
    """User's writing style samples for training."""

    __tablename__ = "style_samples"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Content
    content: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String(50), nullable=False)  # twitter_archive, manual, imported
    
    # Twitter metadata (if from Twitter)
    twitter_id: Mapped[str | None] = mapped_column(String(100), unique=True, index=True)
    original_posted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    
    # Engagement metrics (if available)
    likes_count: Mapped[int | None] = mapped_column(Integer)
    retweets_count: Mapped[int | None] = mapped_column(Integer)
    replies_count: Mapped[int | None] = mapped_column(Integer)
    
    # Embeddings for similarity search
    embedding: Mapped[Vector] = mapped_column(Vector(1536))  # OpenAI embedding dimension
    
    # Analysis
    detected_tone: Mapped[str | None] = mapped_column(String(50))
    detected_topics: Mapped[str | None] = mapped_column(Text)  # Comma-separated
    
    # Timestamps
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
    user: Mapped["User"] = relationship("User", back_populates="style_samples")

    def __repr__(self) -> str:
        return f"<StyleSample(id={self.id}, user_id={self.user_id}, source={self.source})>"
