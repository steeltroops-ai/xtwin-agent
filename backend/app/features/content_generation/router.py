"""Content generation router."""

from typing import Annotated

import structlog
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import ContentGenerationError, ValidationError
from app.features.auth.dependencies import CurrentActiveUser
from app.features.content_generation.service import ContentGenerationService
from app.schemas.tweet import TweetResponse

logger = structlog.get_logger()

router = APIRouter(prefix="/generate", tags=["content-generation"])


class GenerateRequest(BaseModel):
    """Tweet generation request."""

    topic: str | None = Field(None, max_length=200)
    tone: str | None = Field(None, max_length=50)
    use_style: bool = True


class GenerateBatchRequest(BaseModel):
    """Batch tweet generation request."""

    count: int = Field(3, ge=1, le=10)
    topics: list[str] | None = None
    use_style: bool = True


class GenerateReplyRequest(BaseModel):
    """Reply generation request."""

    original_tweet: str = Field(..., min_length=1, max_length=500)
    context: str | None = Field(None, max_length=500)


class ImproveTweetRequest(BaseModel):
    """Tweet improvement request."""

    original_content: str = Field(..., min_length=1, max_length=280)
    improvement_type: str = Field("general", pattern="^(general|clarity|engagement)$")


class GenerateThreadRequest(BaseModel):
    """Thread generation request."""

    topic: str = Field(..., min_length=1, max_length=200)
    num_tweets: int = Field(3, ge=2, le=10)


@router.post("/tweet", response_model=TweetResponse)
async def generate_tweet(
    request: GenerateRequest,
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TweetResponse:
    """
    Generate a single tweet.

    Args:
        request: Generation request
        current_user: Current authenticated user
        db: Database session

    Returns:
        Generated tweet
    """
    try:
        service = ContentGenerationService(db)
        tweet = await service.generate_tweet(
            user_id=current_user.id,
            topic=request.topic,
            tone=request.tone,
            use_style=request.use_style,
        )
        return TweetResponse.model_validate(tweet)
    except (ValidationError, ContentGenerationError) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except Exception as e:
        logger.error("generate_tweet_failed", error=str(e), user_id=current_user.id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate tweet",
        ) from e


@router.post("/tweets/batch", response_model=list[TweetResponse])
async def generate_tweets_batch(
    request: GenerateBatchRequest,
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[TweetResponse]:
    """
    Generate multiple tweets in batch.

    Args:
        request: Batch generation request
        current_user: Current authenticated user
        db: Database session

    Returns:
        List of generated tweets
    """
    try:
        service = ContentGenerationService(db)
        tweets = await service.generate_tweets_batch(
            user_id=current_user.id,
            count=request.count,
            topics=request.topics,
            use_style=request.use_style,
        )
        return [TweetResponse.model_validate(tweet) for tweet in tweets]
    except (ValidationError, ContentGenerationError) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except Exception as e:
        logger.error(
            "generate_tweets_batch_failed", error=str(e), user_id=current_user.id
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate tweets",
        ) from e


@router.post("/reply")
async def generate_reply(
    request: GenerateReplyRequest,
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    """
    Generate a reply to a tweet.

    Args:
        request: Reply generation request
        current_user: Current authenticated user
        db: Database session

    Returns:
        Generated reply
    """
    try:
        service = ContentGenerationService(db)
        reply = await service.generate_reply(
            user_id=current_user.id,
            original_tweet=request.original_tweet,
            context=request.context,
        )
        return {"reply": reply}
    except (ValidationError, ContentGenerationError) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except Exception as e:
        logger.error("generate_reply_failed", error=str(e), user_id=current_user.id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate reply",
        ) from e


@router.post("/improve")
async def improve_tweet(
    request: ImproveTweetRequest,
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    """
    Improve an existing tweet.

    Args:
        request: Improvement request
        current_user: Current authenticated user
        db: Database session

    Returns:
        Improved tweet content
    """
    try:
        service = ContentGenerationService(db)
        improved = await service.improve_tweet(
            user_id=current_user.id,
            original_content=request.original_content,
            improvement_type=request.improvement_type,
        )
        return {"improved_content": improved, "original_content": request.original_content}
    except (ValidationError, ContentGenerationError) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except Exception as e:
        logger.error("improve_tweet_failed", error=str(e), user_id=current_user.id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to improve tweet",
        ) from e


@router.post("/thread")
async def generate_thread(
    request: GenerateThreadRequest,
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    """
    Generate a Twitter thread.

    Args:
        request: Thread generation request
        current_user: Current authenticated user
        db: Database session

    Returns:
        Generated thread tweets
    """
    try:
        service = ContentGenerationService(db)
        tweets = await service.generate_thread(
            user_id=current_user.id,
            topic=request.topic,
            num_tweets=request.num_tweets,
        )
        return {"topic": request.topic, "tweets": tweets, "count": len(tweets)}
    except (ValidationError, ContentGenerationError) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except Exception as e:
        logger.error("generate_thread_failed", error=str(e), user_id=current_user.id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate thread",
        ) from e
