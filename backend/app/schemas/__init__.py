"""Pydantic schemas."""

from app.schemas.trend import (
    InteractionCreate,
    InteractionResponse,
    MutualResponse,
    TrendResponse,
    UserTrendScoreResponse,
)
from app.schemas.tweet import (
    StyleSampleCreate,
    StyleSampleResponse,
    TweetCreate,
    TweetResponse,
    TweetUpdate,
)
from app.schemas.user import UserConfigResponse, UserConfigUpdate, UserResponse

__all__ = [
    "UserResponse",
    "UserConfigResponse",
    "UserConfigUpdate",
    "TweetCreate",
    "TweetUpdate",
    "TweetResponse",
    "StyleSampleCreate",
    "StyleSampleResponse",
    "TrendResponse",
    "UserTrendScoreResponse",
    "InteractionCreate",
    "InteractionResponse",
    "MutualResponse",
]
