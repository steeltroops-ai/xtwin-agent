"""Trend monitoring service."""

from datetime import datetime, timedelta, timezone

import structlog
from sqlalchemy import and_, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.core.llm import cerebras_client, embedding_client
from app.models.trend import Trend, UserTrendScore
from app.models.user import User

from .schemas import (
    TrendCreate,
    TrendListResponse,
    TrendResponse,
    TrendUpdate,
    UserTrendScoreCreate,
    UserTrendScoreResponse,
    UserTrendScoreUpdate,
)

logger = structlog.get_logger()


class TrendMonitoringService:
    """Service for trend monitoring and scoring."""

    def __init__(self, db: AsyncSession):
        """Initialize service."""
        self.db = db

    async def create_trend(self, trend_data: TrendCreate) -> TrendResponse:
        """
        Create a new trend.

        Args:
            trend_data: Trend creation data

        Returns:
            Created trend
        """
        # Check if trend already exists
        stmt = select(Trend).where(
            and_(
                Trend.topic == trend_data.topic,
                Trend.source == trend_data.source,
                Trend.is_active == True,
            )
        )
        result = await self.db.execute(stmt)
        existing_trend = result.scalar_one_or_none()

        if existing_trend:
            # Update existing trend
            existing_trend.volume = trend_data.volume
            existing_trend.velocity = trend_data.velocity
            existing_trend.global_score = trend_data.global_score
            existing_trend.last_updated_at = datetime.now(timezone.utc)
            
            await self.db.commit()
            await self.db.refresh(existing_trend)
            
            logger.info(
                "trend_updated",
                trend_id=existing_trend.id,
                topic=trend_data.topic,
            )
            
            return TrendResponse.model_validate(existing_trend)

        # Create new trend
        trend = Trend(**trend_data.model_dump())
        self.db.add(trend)
        await self.db.commit()
        await self.db.refresh(trend)

        logger.info("trend_created", trend_id=trend.id, topic=trend.topic)

        return TrendResponse.model_validate(trend)

    async def get_trend(self, trend_id: int) -> TrendResponse:
        """
        Get trend by ID.

        Args:
            trend_id: Trend ID

        Returns:
            Trend data

        Raises:
            NotFoundError: If trend not found
        """
        stmt = select(Trend).where(Trend.id == trend_id)
        result = await self.db.execute(stmt)
        trend = result.scalar_one_or_none()

        if not trend:
            raise NotFoundError(f"Trend {trend_id} not found")

        return TrendResponse.model_validate(trend)

    async def update_trend(
        self, trend_id: int, trend_data: TrendUpdate
    ) -> TrendResponse:
        """
        Update trend.

        Args:
            trend_id: Trend ID
            trend_data: Update data

        Returns:
            Updated trend

        Raises:
            NotFoundError: If trend not found
        """
        stmt = select(Trend).where(Trend.id == trend_id)
        result = await self.db.execute(stmt)
        trend = result.scalar_one_or_none()

        if not trend:
            raise NotFoundError(f"Trend {trend_id} not found")

        # Update fields
        update_data = trend_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(trend, field, value)

        trend.last_updated_at = datetime.now(timezone.utc)

        await self.db.commit()
        await self.db.refresh(trend)

        logger.info("trend_updated", trend_id=trend_id)

        return TrendResponse.model_validate(trend)

    async def score_trend_for_user(
        self, user_id: int, trend_id: int
    ) -> UserTrendScoreResponse:
        """
        Calculate and store relevance score for user.

        Args:
            user_id: User ID
            trend_id: Trend ID

        Returns:
            User trend score

        Raises:
            NotFoundError: If user or trend not found
        """
        # Get user
        user_stmt = select(User).where(User.id == user_id)
        user_result = await self.db.execute(user_stmt)
        user = user_result.scalar_one_or_none()

        if not user:
            raise NotFoundError(f"User {user_id} not found")

        # Get trend
        trend_stmt = select(Trend).where(Trend.id == trend_id)
        trend_result = await self.db.execute(trend_stmt)
        trend = trend_result.scalar_one_or_none()

        if not trend:
            raise NotFoundError(f"Trend {trend_id} not found")

        # Calculate relevance score
        relevance_score = await self._calculate_relevance_score(user, trend)

        # Check if score already exists
        score_stmt = select(UserTrendScore).where(
            and_(
                UserTrendScore.user_id == user_id,
                UserTrendScore.trend_id == trend_id,
            )
        )
        score_result = await self.db.execute(score_stmt)
        existing_score = score_result.scalar_one_or_none()

        if existing_score:
            # Update existing score
            existing_score.relevance_score = relevance_score
            existing_score.updated_at = datetime.now(timezone.utc)
            await self.db.commit()
            await self.db.refresh(existing_score)
            
            logger.info(
                "user_trend_score_updated",
                user_id=user_id,
                trend_id=trend_id,
                score=relevance_score,
            )
            
            return UserTrendScoreResponse.model_validate(existing_score)

        # Create new score
        score_data = UserTrendScoreCreate(
            trend_id=trend_id,
            relevance_score=relevance_score,
            interest_match=relevance_score,  # Simplified for now
        )
        
        score = UserTrendScore(
            user_id=user_id,
            **score_data.model_dump(),
        )
        self.db.add(score)
        await self.db.commit()
        await self.db.refresh(score)

        logger.info(
            "user_trend_score_created",
            user_id=user_id,
            trend_id=trend_id,
            score=relevance_score,
        )

        return UserTrendScoreResponse.model_validate(score)

    async def get_relevant_trends(
        self,
        user_id: int,
        min_score: float = 0.5,
        page: int = 1,
        page_size: int = 20,
    ) -> TrendListResponse:
        """
        Get relevant trends for user.

        Args:
            user_id: User ID
            min_score: Minimum relevance score
            page: Page number
            page_size: Items per page

        Returns:
            List of relevant trends
        """
        # Calculate offset
        offset = (page - 1) * page_size

        # Query trends with scores
        stmt = (
            select(UserTrendScore)
            .where(
                and_(
                    UserTrendScore.user_id == user_id,
                    UserTrendScore.relevance_score >= min_score,
                    UserTrendScore.is_dismissed == False,
                )
            )
            .order_by(desc(UserTrendScore.relevance_score))
            .offset(offset)
            .limit(page_size)
        )
        
        result = await self.db.execute(stmt)
        scores = result.scalars().all()

        # Get total count
        count_stmt = select(func.count()).select_from(UserTrendScore).where(
            and_(
                UserTrendScore.user_id == user_id,
                UserTrendScore.relevance_score >= min_score,
                UserTrendScore.is_dismissed == False,
            )
        )
        count_result = await self.db.execute(count_stmt)
        total = count_result.scalar()

        return TrendListResponse(
            trends=[UserTrendScoreResponse.model_validate(score) for score in scores],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def update_user_trend_score(
        self, user_id: int, trend_id: int, update_data: UserTrendScoreUpdate
    ) -> UserTrendScoreResponse:
        """
        Update user trend score.

        Args:
            user_id: User ID
            trend_id: Trend ID
            update_data: Update data

        Returns:
            Updated score

        Raises:
            NotFoundError: If score not found
        """
        stmt = select(UserTrendScore).where(
            and_(
                UserTrendScore.user_id == user_id,
                UserTrendScore.trend_id == trend_id,
            )
        )
        result = await self.db.execute(stmt)
        score = result.scalar_one_or_none()

        if not score:
            raise NotFoundError(f"Score not found for user {user_id} and trend {trend_id}")

        # Update fields
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(score, field, value)

        score.updated_at = datetime.now(timezone.utc)

        await self.db.commit()
        await self.db.refresh(score)

        logger.info("user_trend_score_updated", user_id=user_id, trend_id=trend_id)

        return UserTrendScoreResponse.model_validate(score)

    async def _calculate_relevance_score(self, user: User, trend: Trend) -> float:
        """
        Calculate relevance score using LLM.

        Args:
            user: User object
            trend: Trend object

        Returns:
            Relevance score (0.0 to 1.0)
        """
        # Build prompt for relevance scoring
        prompt = f"""
Analyze the relevance of this trending topic for the user.

TREND:
Topic: {trend.topic}
Description: {trend.description or "N/A"}
Source: {trend.source}
Category: {trend.category or "N/A"}

USER PROFILE:
Username: {user.username}
Email: {user.email}

Rate the relevance on a scale of 0.0 to 1.0, where:
- 0.0 = Completely irrelevant
- 0.5 = Somewhat relevant
- 1.0 = Highly relevant

Consider:
1. Topic alignment with user's likely interests
2. Timeliness and importance
3. Potential for engaging content

Output ONLY a number between 0.0 and 1.0, nothing else.
"""

        try:
            response = await cerebras_client.generate(
                prompt=prompt,
                temperature=0.3,
                max_tokens=10,
            )
            
            # Parse score
            score_str = response.strip()
            score = float(score_str)
            
            # Clamp to valid range
            score = max(0.0, min(1.0, score))
            
            logger.info(
                "relevance_score_calculated",
                user_id=user.id,
                trend_id=trend.id,
                score=score,
            )
            
            return score

        except Exception as e:
            logger.error(
                "relevance_score_calculation_failed",
                user_id=user.id,
                trend_id=trend.id,
                error=str(e),
            )
            # Return default score on error
            return 0.5
