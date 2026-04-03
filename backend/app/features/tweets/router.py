"""Tweet router."""

from typing import Annotated

import structlog
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import NotFoundError, ValidationError
from app.features.auth.dependencies import CurrentActiveUser
from app.features.tweets.service import TweetService
from app.schemas.tweet import TweetCreate, TweetResponse, TweetUpdate

logger = structlog.get_logger()

router = APIRouter(prefix="/tweets", tags=["tweets"])


@router.post("", response_model=TweetResponse, status_code=status.HTTP_201_CREATED)
async def create_tweet(
    tweet_data: TweetCreate,
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TweetResponse:
    """
    Create a new tweet.

    Args:
        tweet_data: Tweet creation data
        current_user: Current authenticated user
        db: Database session

    Returns:
        Created tweet
    """
    try:
        service = TweetService(db)
        tweet = await service.create_tweet(current_user.id, tweet_data)
        return TweetResponse.model_validate(tweet)
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except Exception as e:
        logger.error("create_tweet_failed", error=str(e), user_id=current_user.id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create tweet",
        ) from e


@router.get("", response_model=list[TweetResponse])
async def list_tweets(
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    status_filter: Annotated[str | None, Query(alias="status")] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[TweetResponse]:
    """
    List user's tweets.

    Args:
        current_user: Current authenticated user
        db: Database session
        status_filter: Filter by status (draft, approved, posted, failed)
        limit: Maximum number of tweets to return
        offset: Number of tweets to skip

    Returns:
        List of tweets
    """
    try:
        service = TweetService(db)
        tweets = await service.list_tweets(
            current_user.id,
            status=status_filter,
            limit=limit,
            offset=offset,
        )
        return [TweetResponse.model_validate(tweet) for tweet in tweets]
    except Exception as e:
        logger.error("list_tweets_failed", error=str(e), user_id=current_user.id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list tweets",
        ) from e


@router.get("/stats")
async def get_tweet_stats(
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    """
    Get tweet statistics.

    Args:
        current_user: Current authenticated user
        db: Database session

    Returns:
        Statistics dictionary
    """
    try:
        service = TweetService(db)
        return await service.get_stats(current_user.id)
    except Exception as e:
        logger.error("get_stats_failed", error=str(e), user_id=current_user.id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get statistics",
        ) from e


@router.get("/{tweet_id}", response_model=TweetResponse)
async def get_tweet(
    tweet_id: int,
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TweetResponse:
    """
    Get a tweet by ID.

    Args:
        tweet_id: Tweet ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        Tweet
    """
    try:
        service = TweetService(db)
        tweet = await service.get_tweet(tweet_id, current_user.id)
        return TweetResponse.model_validate(tweet)
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from e
    except Exception as e:
        logger.error("get_tweet_failed", error=str(e), tweet_id=tweet_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get tweet",
        ) from e


@router.patch("/{tweet_id}", response_model=TweetResponse)
async def update_tweet(
    tweet_id: int,
    tweet_data: TweetUpdate,
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TweetResponse:
    """
    Update a tweet.

    Args:
        tweet_id: Tweet ID
        tweet_data: Tweet update data
        current_user: Current authenticated user
        db: Database session

    Returns:
        Updated tweet
    """
    try:
        service = TweetService(db)
        tweet = await service.update_tweet(tweet_id, current_user.id, tweet_data)
        return TweetResponse.model_validate(tweet)
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from e
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except Exception as e:
        logger.error("update_tweet_failed", error=str(e), tweet_id=tweet_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update tweet",
        ) from e


@router.delete("/{tweet_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tweet(
    tweet_id: int,
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    """
    Delete a tweet.

    Args:
        tweet_id: Tweet ID
        current_user: Current authenticated user
        db: Database session
    """
    try:
        service = TweetService(db)
        await service.delete_tweet(tweet_id, current_user.id)
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from e
    except Exception as e:
        logger.error("delete_tweet_failed", error=str(e), tweet_id=tweet_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete tweet",
        ) from e


@router.post("/{tweet_id}/approve", response_model=TweetResponse)
async def approve_tweet(
    tweet_id: int,
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TweetResponse:
    """
    Approve a tweet for posting.

    Args:
        tweet_id: Tweet ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        Approved tweet
    """
    try:
        service = TweetService(db)
        tweet = await service.approve_tweet(tweet_id, current_user.id)
        return TweetResponse.model_validate(tweet)
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from e
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except Exception as e:
        logger.error("approve_tweet_failed", error=str(e), tweet_id=tweet_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to approve tweet",
        ) from e
