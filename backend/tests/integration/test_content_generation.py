"""Integration tests for content generation service."""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import StyleSample, Tweet, User, UserConfig


@pytest.mark.asyncio
class TestContentGeneration:
    """Test content generation endpoints."""

    async def test_generate_tweet_without_style(
        self, client: AsyncClient, auth_headers: dict, test_user: User
    ):
        """Test generating a tweet without style learning."""
        response = await client.post(
            "/v1/generate/tweet",
            headers=auth_headers,
            json={
                "topic": "artificial intelligence",
                "tone": "professional",
