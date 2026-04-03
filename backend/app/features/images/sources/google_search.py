"""Google Custom Search API source for images."""

from typing import Any

import httpx
import structlog

from app.core.exceptions import ExternalServiceError

from .base import ImageSource

logger = structlog.get_logger()


class GoogleSearchSource(ImageSource):
    """
    Google Custom Search API for images.
    Can search Pinterest, general web, or specific sites.
    """

    BASE_URL = "https://www.googleapis.com/customsearch/v1"

    def __init__(self, api_key: str, search_engine_id: str):
        """
        Initialize Google Search source.

        Args:
            api_key: Google API key
            search_engine_id: Custom Search Engine ID
        """
        super().__init__(api_key)
        self.search_engine_id = search_engine_id

    async def search(
        self,
        query: str,
        per_page: int = 10,
        page: int = 1,
        orientation: str | None = None,
        site_restrict: str | None = None,
    ) -> dict[str, Any]:
        """
        Search for images using Google Custom Search.

        Args:
            query: Search query
            per_page: Results per page (max 10)
            page: Page number
            orientation: Image orientation
            site_restrict: Limit to specific site (e.g., "pinterest.com")

        Returns:
            Search results

        Raises:
            ExternalServiceError: If API call fails
        """
        if not self.api_key:
            raise ExternalServiceError("Google API key not configured")

        # Calculate start index (Google uses 1-based indexing)
        start_index = ((page - 1) * per_page) + 1

        params = {
            "key": self.api_key,
            "cx": self.search_engine_id,
            "q": query,
            "searchType": "image",
            "num": min(per_page, 10),
            "start": start_index,
        }

        # Add site restriction if specified
        if site_restrict:
            params["siteSearch"] = site_restrict
            params["siteSearchFilter"] = "i"  # Include only this site

        # Add image size filter
        params["imgSize"] = "large"

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    self.BASE_URL,
                    params=params,
                )
                response.raise_for_status()

                data = response.json()

                images = []
                for item in data.get("items", []):
                    images.append(
                        self._build_image_response(
                            image_id=item["link"].split("/")[-1][:50],
                            url=item["link"],
                            width=item.get("image", {}).get("width", 0),
                            height=item.get("image", {}).get("height", 0),
                            format=item["mime"].split("/")[-1] if "mime" in item else "jpg",
                            source_url=item.get("image", {}).get("contextLink", item["link"]),
                            description=item.get("title"),
                            thumbnail_url=item.get("image", {}).get("thumbnailLink"),
                        )
                    )

                total_results = int(data.get("searchInformation", {}).get("totalResults", 0))

                logger.info(
                    "google_search_success",
                    query=query,
                    site_restrict=site_restrict,
                    results=len(images),
                )

                return {
                    "images": images,
                    "total": total_results,
                    "page": page,
                    "per_page": per_page,
                    "source": f"google_search{'_pinterest' if site_restrict == 'pinterest.com' else ''}",
                }

        except httpx.HTTPStatusError as e:
            logger.error(
                "google_search_failed",
                status_code=e.response.status_code,
                error=str(e),
            )
            raise ExternalServiceError(f"Google Search API error: {e.response.status_code}")

        except Exception as e:
            logger.error("google_search_error", error=str(e))
            raise ExternalServiceError(f"Google Search failed: {str(e)}")

    async def get_image(self, image_id: str) -> dict[str, Any]:
        """
        Get specific image (not supported by Google Search API).

        Args:
            image_id: Image ID

        Returns:
            Image details

        Raises:
            ExternalServiceError: Not supported
        """
        raise ExternalServiceError("Get image by ID not supported by Google Search API")

    async def search_pinterest(
        self,
        query: str,
        per_page: int = 10,
        page: int = 1,
    ) -> dict[str, Any]:
        """
        Search Pinterest specifically via Google.

        Args:
            query: Search query
            per_page: Results per page
            page: Page number

        Returns:
            Pinterest search results
        """
        return await self.search(
            query=query,
            per_page=per_page,
            page=page,
            site_restrict="pinterest.com",
        )
