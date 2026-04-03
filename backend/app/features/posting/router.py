"""Posting automation router."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.features.auth.dependencies import get_current_user
from app.models.user import User

from .schemas import (
    PostNowRequest,
    PostNowResponse,
    TwitterConnectionRequest,
    TwitterConnectionStatus,
)
from .service import PostingService

router = APIRouter(prefix="/posting", tags=["posting"])


@router.post("/twitter/connect", response_model=TwitterConnectionStatus)
async def connect_twitter(
    connection_data: TwitterConnectionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Connect Twitter account."""
    service = PostingService(db)
    return await service.connect_twitter(current_user.id, connection_data)


@router.get("/twitter/status", response_model=TwitterConnectionStatus)
async def get_twitter_status(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get Twitter connection status."""
    service = PostingService(db)
    return await service.get_twitter_status(current_user.id)


@router.post("/twitter/disconnect")
async def disconnect_twitter(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Disconnect Twitter account."""
    service = PostingService(db)
    await service.disconnect_twitter(current_user.id)
    return {"message": "Twitter disconnected successfully"}


@router.post("/post-now", response_model=PostNowResponse)
async def post_now(
    request: PostNowRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Post tweet immediately."""
    service = PostingService(db)
    return await service.post_now(current_user.id, request.tweet_id)
