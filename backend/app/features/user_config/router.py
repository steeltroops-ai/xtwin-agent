"""User configuration router."""

from typing import Annotated

import structlog
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import NotFoundError, ValidationError
from app.features.auth.dependencies import CurrentActiveUser
from app.features.user_config.service import UserConfigService
from app.schemas.user import UserConfigResponse, UserConfigUpdate

logger = structlog.get_logger()

router = APIRouter(prefix="/config", tags=["user-config"])


@router.get("/me", response_model=UserConfigResponse)
async def get_my_config(
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserConfigResponse:
    """
    Get current user's configuration.

    Args:
        current_user: Current authenticated user
        db: Database session

    Returns:
        User configuration
    """
    try:
        service = UserConfigService(db)
        config = await service.get_config(current_user.id)
        return UserConfigResponse.model_validate(config)
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from e
    except Exception as e:
        logger.error("get_config_failed", error=str(e), user_id=current_user.id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve configuration",
        ) from e


@router.patch("/me", response_model=UserConfigResponse)
async def update_my_config(
    config_data: UserConfigUpdate,
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserConfigResponse:
    """
    Update current user's configuration.

    Args:
        config_data: Configuration update data
        current_user: Current authenticated user
        db: Database session

    Returns:
        Updated configuration
    """
    try:
        service = UserConfigService(db)
        config = await service.update_config(current_user.id, config_data)
        return UserConfigResponse.model_validate(config)
    except (NotFoundError, ValidationError) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except Exception as e:
        logger.error("update_config_failed", error=str(e), user_id=current_user.id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update configuration",
        ) from e


@router.post("/me/reset", response_model=UserConfigResponse)
async def reset_my_config(
    current_user: CurrentActiveUser,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserConfigResponse:
    """
    Reset current user's configuration to defaults.

    Args:
        current_user: Current authenticated user
        db: Database session

    Returns:
        Reset configuration
    """
    try:
        service = UserConfigService(db)
        config = await service.reset_config(current_user.id)
        return UserConfigResponse.model_validate(config)
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from e
    except Exception as e:
        logger.error("reset_config_failed", error=str(e), user_id=current_user.id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to reset configuration",
        ) from e
