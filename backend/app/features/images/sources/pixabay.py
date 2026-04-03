"""Pixabay image source."""

from typing import Any

import httpx
import structlog

from app.core.exceptions import ExternalServiceError

from .base import ImageSource

logger = structlog.get_logger()


class PixabaySource(ImageSource):
    """Pixabay API image source."""

    BASE_URL = "https://pixabay.com/api/"

    async def search(
        self,
        query: str,
        per_page: int = 15,
        page: int = 1,
        orientation: str | None = None,
    ) -> dict[str, Any]:
        """
        Search for images on Pixabay.

        Args:
            query: Search query
            per_page: Results per page (max 200)
            page: Page number
            orientation: Image orientation

        Returns:
            Search results

        Raises:
            ExternalServiceError: If API call fails
        """
        if not self.api_key:
            raise ExternalServiceError("Pixabay API key not configured")

        params = {
            "key": self.api_key,
            "q": query,
            "per_page": min(per_page, 200),
            "page": page,
            "image_type": "photo",
        }

        if orientation:
            params["orientation"] = self._normalize_orientation(orientation)

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    self.BASE_URL,
                    params=params,
                )
                response.raise_for_status()

                data = response.json()

                images = [
                    self._build_image_response(
                        image_id=str(hit["id"]),
                        url=hit["largeImageURL"],
                        width=hit["imageWidth"],
                        height=hit["imageHeight"],
                        format="jpg",
                        source_url=hit["pageURL"],
                        photographer=hit["user"],
                        photographer_url=f"https://pixabay.com/users/{hit['user']}-{hit['user_id']}/",
                        description=None,
                        tags=hit["tags"].split(", ") if hit.get("tags") else [],
                        thumbnail_url=hit["previewURL"],
                    )
                    for hit in data.get("hits", [])
                ]

                logger.info(
                    "pixabay_search_success",
                    query=query,
                    results=len(images),
                )

                return {
                    "images": images,
                    "total": data.get("totalHits", 0),
                    "page": page,
                    "per_page": per_page,
                    "source": "pixabay",
                }

        except httpx.HTTPStatusError as e:
            logger.error(
                "pixabay_search_failed",
                status_code=e.response.status_code,
                error=str(e),
            )
            raise ExternalServiceError(f"Pixabay API error: {e.response.status_code}")

        except Exception as e:
            logger.error("pixabay_search_error", error=str(e))
            raise ExternalServiceError(f"Pixabay search failed: {str(e)}")

    async def get_image(self, image_id: str) -> dict[str, Any]:
        """
        Get specific image from Pixabay.

        Args:
            image_id: Pixabay image ID

        Returns:
            Image details

        Raises:
            ExternalServiceError: If API call fails
        """
        if not self.api_key:
            raise ExternalServiceError("Pixabay API key not configured")

        params = {
            "key": self.api_key,
            "id": image_id,
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    self.BASE_URL,
                    params=params,
                )
                response.raise_for_status()

                data = response.json()

                if not data.get("hits"):
                    raise ExternalServiceError(f"Image {image_id} not found")

                hit = data["hits"][0]

                return self._build_image_response(
                    image_id=str(hit["id"]),
                    url=hit["largeImageURL"],
                    width=hit["imageWidth"],
                    height=hit["imageHeight"],
                    format="jpg",
                    source_url=hit["pageURL"],
                    photographer=hit["user"],
                    photographer_url=f"https://pixabay.com/users/{hit['user']}-{hit['user_id']}/",
                    description=None,
                    tags=hit["tags"].split(", ") if hit.get("tags") else [],
                    thumbnail_url=hit["previewURL"],
                )

        except httpx.HTTPStatusError as e:
            logger.error(
                "pixabay_get_image_failed",
                image_id=image_id,
                status_code=e.response.status_code,
            )
            raise ExternalServiceError(f"Pixabay API error: {e.response.status_code}")

        except Exception as e:
            logger.error("pixabay_get_image_error", image_id=image_id, error=str(e))
            raise ExternalServiceError(f"Pixabay get image failed: {str(e)}")
