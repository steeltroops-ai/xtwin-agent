"""Tweet and style sample schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class TweetCreate(BaseModel):
    """Tweet creation schema."""

    content: str = Field(..., min_length=1, max_length=280)
    tone: str = Field(..., max_length=50)
    topics: str
    generation_prompt: str | None = None
    model_used: str | None = None


class TweetUpdate(BaseModel):
    """Tweet update schema."""

    content: str | None = Field(None, min_length=1, max_length=280)
    tone: str | None = Field(None, max_length=50)
    topics: str | None = None
    status: str | None = Field(None, pattern="^(draft|approved|posted|failed)$")
    quality_score: float | None = Field(None, ge=0.0, le=1.0)


class TweetResponse(BaseModel):
    """Tweet response schema."""

    id: int
    user_id: int
    content: str
    tone: str
    topics: str
    generation_prompt: str | None
    model_used: str | None
    status: str
    twitter_id: str | None
    posted_at: datetime | None
    likes_count: int
    retweets_count: int
    replies_count: int
    impressions_count: int
    quality_score: float | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class StyleSampleCreate(BaseModel):
    """Style sample creation schema."""

    content: str = Field(..., min_length=1, max_length=280)
    source: str = Field(..., max_length=50)
    twitter_id: str | None = Field(None, max_length=100)
    original_posted_at: datetime | None = None
    likes_count: int | None = None
    retweets_count: int | None = None
    replies_count: int | None = None


class StyleSampleResponse(BaseModel):
    """Style sample response schema."""

    id: int
    user_id: int
    content: str
    source: str
    twitter_id: str | None
    original_posted_at: datetime | None
    likes_count: int | None
    retweets_count: int | None
    replies_count: int | None
    detected_tone: str | None
    detected_topics: str | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
