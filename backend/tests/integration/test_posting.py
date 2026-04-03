"""Integration tests for posting automation."""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tweet import Tweet


@pytest.mark.asyncio
async def test_get_twitter_status_not_connected(
    client: AsyncClient,
    auth_headers: dict,
):
    """Test getting Twitter status when not connected."""
    response = await client.get(
        "/v1/posting/twitter/status",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["connected"] is False
    assert data["username"] is None


@pytest.mark.asyncio
async def test_disconnect_twitter(
    client: AsyncClient,
    auth_headers: dict,
):
    """Test disconnecting Twitter."""
    response = await client.post(
        "/v1/posting/twitter/disconnect",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert "message" in data


@pytest.mark.asyncio
async def test_post_now_tweet_not_found(
    client: AsyncClient,
    auth_headers: dict,
):
    """Test posting non-existent tweet."""
    response = await client.post(
        "/v1/posting/post-now",
        json={"tweet_id": 99999},
        headers=auth_headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_post_now_tweet_not_approved(
    client: AsyncClient,
    auth_headers: dict,
    test_user,
    db_session: AsyncSession,
):
    """Test posting unapproved tweet."""
    # Create draft tweet
    tweet = Tweet(
        user_id=test_user.id,
        content="Test tweet",
        status="draft",
    )
    db_session.add(tweet)
    await db_session.commit()
    await db_session.refresh(tweet)

    response = await client.post(
        "/v1/posting/post-now",
        json={"tweet_id": tweet.id},
        headers=auth_headers,
    )

    assert response.status_code == 400
