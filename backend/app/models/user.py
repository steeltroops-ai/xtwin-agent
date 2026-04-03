"""User models."""

from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.config import UserConfig
    from app.models.image import Image
    from app.models.trend import Interaction, Mutual, UserTrendScore
    from app.models.tweet import StyleSample, Tweet


class User(Base):
    """User account model."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    full_name: Mapped[str | None] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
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
    credentials: Mapped["UserCredentials"] = relationship(
        "UserCredentials",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    config: Mapped["UserConfig"] = relationship(
        "UserConfig",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    tweets: Mapped[list["Tweet"]] = relationship(
        "Tweet",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    style_samples: Mapped[list["StyleSample"]] = relationship(
        "StyleSample",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    trend_scores: Mapped[list["UserTrendScore"]] = relationship(
        "UserTrendScore",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    interactions: Mapped[list["Interaction"]] = relationship(
        "Interaction",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    mutuals: Mapped[list["Mutual"]] = relationship(
        "Mutual",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    images: Mapped[list["Image"]] = relationship(
        "Image",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username={self.username}, email={self.email})>"


class UserCredentials(Base):
    """User credentials (passwords, API keys) - encrypted at rest."""

    __tablename__ = "user_credentials"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(nullable=False, unique=True, index=True)
    
    # Password hash (bcrypt)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    
    # Twitter API credentials (encrypted)
    twitter_api_key_encrypted: Mapped[str | None] = mapped_column(Text)
    twitter_api_secret_encrypted: Mapped[str | None] = mapped_column(Text)
    twitter_access_token_encrypted: Mapped[str | None] = mapped_column(Text)
    twitter_access_secret_encrypted: Mapped[str | None] = mapped_column(Text)
    twitter_bearer_token_encrypted: Mapped[str | None] = mapped_column(Text)
    
    # Metadata
    twitter_connected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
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
    user: Mapped["User"] = relationship("User", back_populates="credentials")

    def __repr__(self) -> str:
        return f"<UserCredentials(id={self.id}, user_id={self.user_id})>"
