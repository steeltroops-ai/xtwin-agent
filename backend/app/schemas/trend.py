"""Trend and interaction schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class TrendResponse(BaseModel):
    """Trend response schema."""

    id: int
    topic: str
    source: str
    description: str | None
    url: str | None
    volume: int
    velocity: float
    global_score: float
    category: str | None
    tags: str | None
    is_active: bool
    first_seen_at: datetime
    last_updated_at: datetime
    expires_at: datetime | None

    class Config:
        from_attributes = True


class UserTrendScoreResponse(BaseModel):
    """User trend score response schema."""

    id: int
    user_id: int
    trend_id: int
    relevance_score: float
    interest_match: float
    is_dismissed: bool
    is_bookmarked: bool
    content_generated: bool
    scored_at: datetime
    updated_at: datetime
    trend: TrendResponse | None = None

    class Config:
        from_attributes = True


class InteractionCreate(BaseModel):
    """Interaction creation schema."""

    twitter_user_id: str = Field(..., max_length=100)
    twitter_username: str = Field(..., max_length=100)
    interaction_type: str = Field(..., max_length=50)
    tweet_id: str = Field(..., max_length=100)
    tweet_content: str | None = None
    interaction_at: datetime


class InteractionResponse(BaseModel):
    """Interaction response schema."""

    id: int
    user_id: int
    twitter_user_id: str
    twitter_username: str
    interaction_type: str
    tweet_id: str
    tweet_content: str | None
    response_status: str
    response_content: str | None
    response_tweet_id: str | None
    sentiment: str | None
    sentiment_score: float | None
    interaction_at: datetime
    responded_at: datetime | None
    created_at: datetime

    class Config:
        from_attributes = True


class MutualResponse(BaseModel):
    """Mutual follower response schema."""

    id: int
    user_id: int
    twitter_user_id: str
    twitter_username: str
    twitter_display_name: str | None
    follower_count: int | None
    following_count: int | None
    interaction_count: int
    last_interaction_at: datetime | None
    is_active: bool
    mutual_since: datetime
    last_checked_at: datetime

    class Config:
        from_attributes = True
