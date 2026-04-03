"""User schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class UserResponse(BaseModel):
    """User response schema."""

    id: int
    email: str
    username: str
    full_name: str | None
    is_active: bool
    is_superuser: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserConfigResponse(BaseModel):
    """User configuration response schema."""

    id: int
    user_id: int
    posts_per_day: int
    posting_hours_start: int
    posting_hours_end: int
    timezone: str
    topics: str
    tone: str
    include_hashtags: bool
    include_emojis: bool
    max_hashtags: int
    auto_reply_enabled: bool
    reply_to_mutuals_only: bool
    min_follower_count_for_reply: int
    content_review_required: bool
    avoid_controversial_topics: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserConfigUpdate(BaseModel):
    """User configuration update schema."""

    posts_per_day: int | None = Field(None, ge=1, le=20)
    posting_hours_start: int | None = Field(None, ge=0, le=23)
    posting_hours_end: int | None = Field(None, ge=0, le=23)
    timezone: str | None = Field(None, max_length=50)
    topics: str | None = None
    tone: str | None = Field(None, max_length=50)
    include_hashtags: bool | None = None
    include_emojis: bool | None = None
    max_hashtags: int | None = Field(None, ge=0, le=10)
    auto_reply_enabled: bool | None = None
    reply_to_mutuals_only: bool | None = None
    min_follower_count_for_reply: int | None = Field(None, ge=0)
    content_review_required: bool | None = None
    avoid_controversial_topics: bool | None = None
