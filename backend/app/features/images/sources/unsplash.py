"""Unsplash image source."""

from typing import Any

import httpx
import structlog

from app.core.exceptions import ExternalServiceError

from .base import ImageSource

logger = structlog.get_logger()


class UnsplashSource(ImageSource):
    """Unsplash API image source."""

    BASE_URL = "https://api.unsplash.com"

    async def search(
        self,
        query: str,
        per_page: int = 15,
        page: int = 1,
        orientation: str | None = None,
    ) -> dict[str, Any]:
        """
        Search for images on Unsplash.

        Args:
            query: Search query
            per_page: Results per page (max 30)
            page: Page number
            orientation: Image orientation

        Returns:
            Search results

        Raises:
            ExternalServiceError: If API call fails
        """
        if not self.api_key:
            raise ExternalServiceError("Unsplash API key not configured")

        params = {
            "query": query,
            "per_page": min(per_page, 30),
            "page": page,
        }

        if orientation:
            params["orientation"] = self._normalize_orientation(orientation)

        headers = {"Authorization": f"Client-ID {self.api_key}"}

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/search/photos",
                    params=params,
                    headers=headers,
                )
                response.raise_for_status()

                data = response.json()

                images = [
                    self._build_image_response(
                        image_id=photo["id"],
                        url=photo["urls"]["regular"],
                        width=photo["width"],
                        height=photo["height"],
                        format="jpg",
                        source_url=photo["links"]["html"],
                        photographer=photo["user"]["name"],
                        photographer_url=photo["user"]["links"]["html"],
                        description=photo.get("description") or photo.get("alt_description"),
                        tags=[tag["title"] for tag in photo.get("tags", [])[:5]],
                        thumbnail_url=photo["urls"]["small"],
                    )
                    for photo in data.get("results", [])
                ]

                logger.info(
                    "unsplash_search_success",
                    query=query,
                    results=len(images),
                )

                return {
                    "images": images,
                    "total": data.get("total", 0),
                    "page": page,
                    "per_page": per_page,
                    "source": "unsplash",
                }

        except httpx.HTTPStatusError as e:
            logger.error(
                "unsplash_search_failed",
                status_code=e.response.status_code,
                error=str(e),
            )
            raise ExternalServiceError(f"Unsplash API error: {e.response.status_code}")

        except Exception as e:
            logger.error("unsplash_search_error", error=str(e))
            raise ExternalServiceError(f"Unsplash search failed: {str(e)}")

    async def get_image(self, image_id: str) -> dict[str, Any]:
        """
        Get specific image from Unsplash.

        Args:
            image_id: Unsplash photo ID

        Returns:
            Image details

        Raises:
            ExternalServiceError: If API call fails
        """
        if not self.api_key:
            raise ExternalServiceError("Unsplash API key not configured")

        headers = {"Authorization": f"Client-ID {self.api_key}"}

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/photos/{image_id}",
                    headers=headers,
                )
                response.raise_for_status()

                photo = response.json()

                return self._build_image_response(
                    image_id=photo["id"],
                    url=photo["urls"]["regular"],
                    width=photo["width"],
                    height=photo["height"],
                    format="jpg",
                    source_url=photo["links"]["html"],
                    photographer=photo["user"]["name"],
                    photographer_url=photo["user"]["links"]["html"],
                    description=photo.get("description") or photo.get("alt_description"),
                    tags=[tag["title"] for tag in photo.get("tags", [])[:5]],
                    thumbnail_url=photo["urls"]["small"],
                )

        except httpx.HTTPStatusError as e:
            logger.error(
                "unsplash_get_image_failed",
                image_id=image_id,
                status_code=e.response.status_code,
            )
            raise ExternalServiceError(f"Unsplash API error: {e.response.status_code}")

        except Exception as e:
            logger.error("unsplash_get_image_error", image_id=image_id, error=str(e))
            raise ExternalServiceError(f"Unsplash get image failed: {str(e)}")
