"""Pexels image source."""

from typing import Any

import httpx
import structlog

from app.core.exceptions import ExternalServiceError

from .base import ImageSource

logger = structlog.get_logger()


class PexelsSource(ImageSource):
    """Pexels API image source."""

    BASE_URL = "https://api.pexels.com/v1"

    async def search(
        self,
        query: str,
        per_page: int = 15,
        page: int = 1,
        orientation: str | None = None,
    ) -> dict[str, Any]:
        """
        Search for images on Pexels.

        Args:
            query: Search query
            per_page: Results per page (max 80)
            page: Page number
            orientation: Image orientation

        Returns:
            Search results

        Raises:
            ExternalServiceError: If API call fails
        """
        if not self.api_key:
            raise ExternalServiceError("Pexels API key not configured")

        params = {
            "query": query,
            "per_page": min(per_page, 80),
            "page": page,
        }

        if orientation:
            params["orientation"] = self._normalize_orientation(orientation)

        headers = {"Authorization": self.api_key}

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/search",
                    params=params,
                    headers=headers,
                )
                response.raise_for_status()

                data = response.json()

                images = [
                    self._build_image_response(
                        image_id=str(photo["id"]),
                        url=photo["src"]["large2x"],
                        width=photo["width"],
                        height=photo["height"],
                        format="jpg",
                        source_url=photo["url"],
                        photographer=photo["photographer"],
                        photographer_url=photo["photographer_url"],
                        description=photo.get("alt"),
                        thumbnail_url=photo["src"]["medium"],
                    )
                    for photo in data.get("photos", [])
                ]

                logger.info(
                    "pexels_search_success",
                    query=query,
                    results=len(images),
                )

                return {
                    "images": images,
                    "total": data.get("total_results", 0),
                    "page": page,
                    "per_page": per_page,
                    "source": "pexels",
                }

        except httpx.HTTPStatusError as e:
            logger.error(
                "pexels_search_failed",
                status_code=e.response.status_code,
                error=str(e),
            )
            raise ExternalServiceError(f"Pexels API error: {e.response.status_code}")

        except Exception as e:
            logger.error("pexels_search_error", error=str(e))
            raise ExternalServiceError(f"Pexels search failed: {str(e)}")

    async def get_image(self, image_id: str) -> dict[str, Any]:
        """
        Get specific image from Pexels.

        Args:
            image_id: Pexels photo ID

        Returns:
            Image details

        Raises:
            ExternalServiceError: If API call fails
        """
        if not self.api_key:
            raise ExternalServiceError("Pexels API key not configured")

        headers = {"Authorization": self.api_key}

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/photos/{image_id}",
                    headers=headers,
                )
                response.raise_for_status()

                photo = response.json()

                return self._build_image_response(
                    image_id=str(photo["id"]),
                    url=photo["src"]["large2x"],
                    width=photo["width"],
                    height=photo["height"],
                    format="jpg",
                    source_url=photo["url"],
                    photographer=photo["photographer"],
                    photographer_url=photo["photographer_url"],
                    description=photo.get("alt"),
                    thumbnail_url=photo["src"]["medium"],
                )

        except httpx.HTTPStatusError as e:
            logger.error(
                "pexels_get_image_failed",
                image_id=image_id,
                status_code=e.response.status_code,
            )
            raise ExternalServiceError(f"Pexels API error: {e.response.status_code}")

        except Exception as e:
            logger.error("pexels_get_image_error", image_id=image_id, error=str(e))
            raise ExternalServiceError(f"Pexels get image failed: {str(e)}")
