"""Trend monitoring router."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.features.auth.dependencies import get_current_user
from app.models.user import User

from .schemas import (
    TrendCreate,
    TrendListResponse,
    TrendResponse,
    TrendUpdate,
    UserTrendScoreResponse,
    UserTrendScoreUpdate,
)
from .service import TrendMonitoringService

router = APIRouter(prefix="/trends", tags=["trends"])


@router.post("", response_model=TrendResponse, status_code=201)
async def create_trend(
    trend_data: TrendCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create or update a trend."""
    service = TrendMonitoringService(db)
    return await service.create_trend(trend_data)


@router.get("/{trend_id}", response_model=TrendResponse)
async def get_trend(
    trend_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get trend by ID."""
    service = TrendMonitoringService(db)
    return await service.get_trend(trend_id)


@router.patch("/{trend_id}", response_model=TrendResponse)
async def update_trend(
    trend_id: int,
    trend_data: TrendUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update trend."""
    service = TrendMonitoringService(db)
    return await service.update_trend(trend_id, trend_data)


@router.post("/{trend_id}/score", response_model=UserTrendScoreResponse)
async def score_trend(
    trend_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Calculate relevance score for trend."""
    service = TrendMonitoringService(db)
    return await service.score_trend_for_user(current_user.id, trend_id)


@router.get("/relevant/me", response_model=TrendListResponse)
async def get_relevant_trends(
    min_score: float = Query(default=0.5, ge=0.0, le=1.0),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get relevant trends for current user."""
    service = TrendMonitoringService(db)
    return await service.get_relevant_trends(
        current_user.id,
        min_score=min_score,
        page=page,
        page_size=page_size,
    )


@router.patch("/{trend_id}/score", response_model=UserTrendScoreResponse)
async def update_trend_score(
    trend_id: int,
    update_data: UserTrendScoreUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update user trend score (dismiss, bookmark, etc)."""
    service = TrendMonitoringService(db)
    return await service.update_user_trend_score(
        current_user.id, trend_id, update_data
    )
