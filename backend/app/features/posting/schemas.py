"""Posting automation schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class PostScheduleCreate(BaseModel):
    """Schema for creating a post schedule."""

    tweet_id: int
    scheduled_for: datetime


class PostScheduleResponse(BaseModel):
    """Schema for post schedule response."""

    id: int
    tweet_id: int
    scheduled_for: datetime
    status: str
    posted_at: datetime | None
    twitter_id: str | None
    error_message: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class PostNowRequest(BaseModel):
    """Schema for posting immediately."""

    tweet_id: int


class PostNowResponse(BaseModel):
    """Schema for immediate post response."""

    success: bool
    twitter_id: str | None
    error_message: str | None
    posted_at: datetime | None


class TwitterConnectionStatus(BaseModel):
    """Schema for Twitter connection status."""

    connected: bool
    username: str | None
    user_id: str | None
    last_checked: datetime | None


class TwitterConnectionRequest(BaseModel):
    """Schema for Twitter connection request."""

    api_key: str = Field(..., min_length=1)
    api_secret: str = Field(..., min_length=1)
    access_token: str = Field(..., min_length=1)
    access_token_secret: str = Field(..., min_length=1)
