"""Style learning router."""

from typing import Annotated

import structlog
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import ValidationError
from app.features.auth.dependencies import CurrentActiveUser
from app.features.style_learning.service import StyleLearningService
from app.schemas.tweet import StyleSampleCreate, StyleSampleResponse

logger = structlog.get_logger()

router = APIRouter(prefix="/style", tags=["style-learning"])


@router.post(
    "/samples", response_model=StyleSampleResponse, status_code=status.HTTP_201_CREATED
)
async def add_style_sample(
    sample_data: StyleSampleCreate,
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StyleSampleResponse:
    """
    Add a style sample for learning.

    Args:
        sample_data: Style sample data
        current_user: Current authenticated user
        db: Database session

    Returns:
        Created style sample with embedding
    """
    try:
        service = StyleLearningService(db)
        sample = await service.add_style_sample(current_user.id, sample_data)
        return StyleSampleResponse.model_validate(sample)
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except Exception as e:
        logger.error("add_style_sample_failed", error=str(e), user_id=current_user.id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add style sample",
        ) from e


@router.post("/samples/batch", response_model=list[StyleSampleResponse])
async def add_style_samples_batch(
    samples: list[StyleSampleCreate],
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[StyleSampleResponse]:
    """
    Add multiple style samples in batch.

    Args:
        samples: List of style sample data
        current_user: Current authenticated user
        db: Database session

    Returns:
        List of created style samples
    """
    try:
        service = StyleLearningService(db)
        created_samples = await service.add_style_samples_batch(
            current_user.id, samples
        )
        return [StyleSampleResponse.model_validate(s) for s in created_samples]
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except Exception as e:
        logger.error(
            "add_style_samples_batch_failed", error=str(e), user_id=current_user.id
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add style samples",
        ) from e


@router.get("/samples", response_model=list[StyleSampleResponse])
async def get_style_samples(
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: Annotated[int, Query(ge=1, le=1000)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[StyleSampleResponse]:
    """
    Get user's style samples.

    Args:
        current_user: Current authenticated user
        db: Database session
        limit: Maximum number of samples
        offset: Number of samples to skip

    Returns:
        List of style samples
    """
    try:
        service = StyleLearningService(db)
        samples = await service.get_style_samples(
            current_user.id, limit=limit, offset=offset
        )
        return [StyleSampleResponse.model_validate(s) for s in samples]
    except Exception as e:
        logger.error("get_style_samples_failed", error=str(e), user_id=current_user.id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get style samples",
        ) from e


@router.post("/samples/similar", response_model=list[dict])
async def find_similar_samples(
    content: str,
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: Annotated[int, Query(ge=1, le=20)] = 5,
) -> list[dict]:
    """
    Find similar style samples using vector similarity.

    Args:
        content: Content to find similar samples for
        current_user: Current authenticated user
        db: Database session
        limit: Maximum number of results

    Returns:
        List of similar samples with similarity scores
    """
    try:
        service = StyleLearningService(db)
        similar = await service.find_similar_samples(
            current_user.id, content, limit=limit
        )

        return [
            {
                "sample": StyleSampleResponse.model_validate(sample),
                "similarity_score": score,
            }
            for sample, score in similar
        ]
    except Exception as e:
        logger.error(
            "find_similar_samples_failed", error=str(e), user_id=current_user.id
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to find similar samples",
        ) from e


@router.get("/profile")
async def get_style_profile(
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    """
    Get comprehensive style profile.

    Args:
        current_user: Current authenticated user
        db: Database session

    Returns:
        Style profile with analysis
    """
    try:
        service = StyleLearningService(db)
        profile = await service.build_style_profile(current_user.id)
        return profile
    except Exception as e:
        logger.error("get_style_profile_failed", error=str(e), user_id=current_user.id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get style profile",
        ) from e


@router.delete("/samples/{sample_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_style_sample(
    sample_id: int,
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    """
    Delete a style sample.

    Args:
        sample_id: Sample ID
        current_user: Current authenticated user
        db: Database session
    """
    try:
        service = StyleLearningService(db)
        await service.delete_style_sample(current_user.id, sample_id)
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from e
    except Exception as e:
        logger.error(
            "delete_style_sample_failed",
            error=str(e),
            user_id=current_user.id,
            sample_id=sample_id,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete style sample",
        ) from e
