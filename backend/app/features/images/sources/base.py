"""Base class for image sources."""

from abc import ABC, abstractmethod
from typing import Any

import structlog

logger = structlog.get_logger()


class ImageSource(ABC):
    """Abstract base class for image sources."""

    def __init__(self, api_key: str | None = None):
        """
        Initialize image source.

        Args:
            api_key: API key for the service
        """
        self.api_key = api_key
        self.source_name = self.__class__.__name__.replace("Source", "").lower()

    @abstractmethod
    async def search(
        self,
        query: str,
        per_page: int = 15,
        page: int = 1,
        orientation: str | None = None,
    ) -> dict[str, Any]:
        """
        Search for images.

        Args:
            query: Search query
            per_page: Results per page
            page: Page number
            orientation: Image orientation (landscape, portrait, square)

        Returns:
            Search results with images and metadata
        """
        pass

    @abstractmethod
    async def get_image(self, image_id: str) -> dict[str, Any]:
        """
        Get specific image details.

        Args:
            image_id: Image ID

        Returns:
            Image details
        """
        pass

    def _normalize_orientation(self, orientation: str | None) -> str | None:
        """
        Normalize orientation parameter for API.

        Args:
            orientation: Orientation string

        Returns:
            Normalized orientation
        """
        if not orientation:
            return None

        orientation_map = {
            "landscape": "landscape",
            "portrait": "portrait",
            "square": "square",
        }

        return orientation_map.get(orientation.lower())

    def _build_image_response(
        self,
        image_id: str,
        url: str,
        width: int,
        height: int,
        format: str,
        source_url: str,
        photographer: str | None = None,
        photographer_url: str | None = None,
        description: str | None = None,
        tags: list[str] | None = None,
        thumbnail_url: str | None = None,
    ) -> dict[str, Any]:
        """
        Build standardized image response.

        Args:
            image_id: Image ID
            url: Image URL
            width: Image width
            height: Image height
            format: Image format
            source_url: Source URL
            photographer: Photographer name
            photographer_url: Photographer URL
            description: Image description
            tags: Image tags
            thumbnail_url: Thumbnail URL

        Returns:
            Standardized image response
        """
        return {
            "id": f"{self.source_name}_{image_id}",
            "url": url,
            "width": width,
            "height": height,
            "format": format,
            "source_info": {
                "source": self.source_name,
                "source_id": image_id,
                "source_url": source_url,
                "photographer": photographer,
                "photographer_url": photographer_url,
            },
            "description": description,
            "tags": tags or [],
            "thumbnail_url": thumbnail_url,
        }
