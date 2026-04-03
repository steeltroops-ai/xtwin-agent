"""Trend monitoring schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class TrendBase(BaseModel):
    """Base trend schema."""

    topic: str = Field(..., min_length=1, max_length=255)
    source: str = Field(..., min_length=1, max_length=50)
    description: str | None = None
    url: str | None = None
    volume: int = Field(default=0, ge=0)
    velocity: float = Field(default=0.0)
    global_score: float = Field(default=0.0, ge=0.0, le=1.0)
    category: str | None = None
    tags: str | None = None


class TrendCreate(TrendBase):
    """Schema for creating a trend."""

    pass


class TrendUpdate(BaseModel):
    """Schema for updating a trend."""

    volume: int | None = Field(default=None, ge=0)
    velocity: float | None = None
    global_score: float | None = Field(default=None, ge=0.0, le=1.0)
    is_active: bool | None = None


class TrendResponse(TrendBase):
    """Schema for trend response."""

    id: int
    is_active: bool
    first_seen_at: datetime
    last_updated_at: datetime
    expires_at: datetime | None

    class Config:
        from_attributes = True


class UserTrendScoreBase(BaseModel):
    """Base user trend score schema."""

    relevance_score: float = Field(..., ge=0.0, le=1.0)
    interest_match: float = Field(default=0.0, ge=0.0, le=1.0)


class UserTrendScoreCreate(UserTrendScoreBase):
    """Schema for creating user trend score."""

    trend_id: int


class UserTrendScoreUpdate(BaseModel):
    """Schema for updating user trend score."""

    is_dismissed: bool | None = None
    is_bookmarked: bool | None = None
    content_generated: bool | None = None


class UserTrendScoreResponse(UserTrendScoreBase):
    """Schema for user trend score response."""

    id: int
    user_id: int
    trend_id: int
    is_dismissed: bool
    is_bookmarked: bool
    content_generated: bool
    scored_at: datetime
    updated_at: datetime
    trend: TrendResponse

    class Config:
        from_attributes = True


class TrendListResponse(BaseModel):
    """Schema for trend list response."""

    trends: list[UserTrendScoreResponse]
    total: int
    page: int
    page_size: int
