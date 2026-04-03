"""Integration tests for trend monitoring."""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.trend import Trend


@pytest.mark.asyncio
async def test_create_trend(
    client: AsyncClient,
    auth_headers: dict,
    db_session: AsyncSession,
):
    """Test creating a trend."""
    trend_data = {
        "topic": "AI Revolution",
        "source": "twitter",
        "description": "Latest developments in AI",
        "url": "https://twitter.com/trending/ai",
        "volume": 10000,
        "velocity": 0.8,
        "global_score": 0.9,
        "category": "technology",
        "tags": "ai,ml,tech",
    }

    response = await client.post(
        "/v1/trends",
        json=trend_data,
        headers=auth_headers,
    )

    assert response.status_code == 201
    data = response.json()
    assert data["topic"] == trend_data["topic"]
    assert data["source"] == trend_data["source"]
    assert data["volume"] == trend_data["volume"]


@pytest.mark.asyncio
async def test_get_trend(
    client: AsyncClient,
    auth_headers: dict,
    db_session: AsyncSession,
):
    """Test getting a trend."""
    # Create trend
    trend = Trend(
        topic="Test Trend",
        source="twitter",
        volume=5000,
        velocity=0.5,
        global_score=0.7,
    )
    db_session.add(trend)
    await db_session.commit()
    await db_session.refresh(trend)

    # Get trend
    response = await client.get(
        f"/v1/trends/{trend.id}",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == trend.id
    assert data["topic"] == "Test Trend"


@pytest.mark.asyncio
async def test_update_trend(
    client: AsyncClient,
    auth_headers: dict,
    db_session: AsyncSession,
):
    """Test updating a trend."""
    # Create trend
    trend = Trend(
        topic="Test Trend",
        source="twitter",
        volume=5000,
        velocity=0.5,
        global_score=0.7,
    )
    db_session.add(trend)
    await db_session.commit()
    await db_session.refresh(trend)

    # Update trend
    update_data = {
        "volume": 10000,
        "velocity": 0.9,
        "global_score": 0.95,
    }

    response = await client.patch(
        f"/v1/trends/{trend.id}",
        json=update_data,
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["volume"] == 10000
    assert data["velocity"] == 0.9


@pytest.mark.asyncio
async def test_score_trend_for_user(
    client: AsyncClient,
    auth_headers: dict,
    test_user,
    db_session: AsyncSession,
):
    """Test scoring a trend for user."""
    # Create trend
    trend = Trend(
        topic="Python 4.0 Released",
        source="hackernews",
        description="Major new Python release",
        volume=15000,
        velocity=0.95,
        global_score=0.9,
        category="technology",
    )
    db_session.add(trend)
    await db_session.commit()
    await db_session.refresh(trend)

    # Score trend
    response = await client.post(
        f"/v1/trends/{trend.id}/score",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["trend_id"] == trend.id
    assert data["user_id"] == test_user.id
    assert 0.0 <= data["relevance_score"] <= 1.0


@pytest.mark.asyncio
async def test_get_relevant_trends(
    client: AsyncClient,
    auth_headers: dict,
    test_user,
    db_session: AsyncSession,
):
    """Test getting relevant trends for user."""
    # Create trends
    trends = [
        Trend(
            topic=f"Trend {i}",
            source="twitter",
            volume=1000 * i,
            velocity=0.5,
            global_score=0.7,
        )
        for i in range(5)
    ]
    for trend in trends:
        db_session.add(trend)
    await db_session.commit()

    # Get relevant trends
    response = await client.get(
        "/v1/trends/relevant/me?min_score=0.0&page=1&page_size=10",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert "trends" in data
    assert "total" in data
    assert "page" in data


@pytest.mark.asyncio
async def test_update_user_trend_score(
    client: AsyncClient,
    auth_headers: dict,
    test_user,
    db_session: AsyncSession,
):
    """Test updating user trend score."""
    # Create trend and score it
    trend = Trend(
        topic="Test Trend",
        source="twitter",
        volume=5000,
        velocity=0.5,
        global_score=0.7,
    )
    db_session.add(trend)
    await db_session.commit()
    await db_session.refresh(trend)

    # Score trend first
    await client.post(
        f"/v1/trends/{trend.id}/score",
        headers=auth_headers,
    )

    # Update score
    update_data = {
        "is_dismissed": True,
    }

    response = await client.patch(
        f"/v1/trends/{trend.id}/score",
        json=update_data,
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["is_dismissed"] is True
