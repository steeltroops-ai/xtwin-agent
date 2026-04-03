# Trend Engine

## Overview

The Trend Engine monitors multiple data sources to identify trending topics, breaking news, and relevant conversations. It provides the Research Agent with timely content opportunities that align with the user's interests and expertise.

## Data Sources

### 1. Twitter Trends API

**Primary source for real-time trending topics**

```python
import tweepy

class TwitterTrendMonitor:
    def __init__(self, api_credentials):
        self.client = tweepy.Client(**api_credentials)
    
    async def get_trending_topics(self, woeid: int = 1) -> List[dict]:
        """Fetch current trending topics
        
        Args:
            woeid: Where On Earth ID (1 = worldwide, 23424977 = US)
        """
        trends = self.client.get_place_trends(id=woeid)
        
        return [
            {
                "name": trend["name"],
                "tweet_volume": trend.get("tweet_volume"),
                "url": trend["url"],
                "source": "twitter",
                "detected_at": datetime.now()
            }
            for trend in trends[0]["trends"]
        ]
```

**Update Frequency**: Every 15-30 minutes

**Rate Limits**: 75 requests per 15 minutes

### 2. Reddit API

**Early trend detection from niche communities**

```python
import praw

class RedditTrendMonitor:
    def __init__(self, credentials):
        self.reddit = praw.Reddit(**credentials)
    
    async def get_hot_posts(self, subreddits: List[str]) -> List[dict]:
        """Fetch hot posts from relevant subreddits"""
        
        posts = []
        for subreddit_name in subreddits:
            subreddit = self.reddit.subreddit(subreddit_name)
            
            for post in subreddit.hot(limit=10):
                posts.append({
                    "title": post.title,
                    "score": post.score,
                    "url": post.url,
                    "subreddit": subreddit_name,
                    "comments": post.num_comments,
                    "source": "reddit",
                    "detected_at": datetime.now()
                })
        
        return posts
```

**Recommended Subreddits by Category**:
- Tech: r/technology, r/programming, r/MachineLearning
- Startups: r/startups, r/entrepreneur
- AI: r/artificial, r/OpenAI, r/LocalLLaMA
- Science: r/science, r/Futurology

**Update Frequency**: Every 30 minutes

**Rate Limits**: 60 requests per minute

### 3. Hacker News API

**Tech and startup trends**

```python
import requests

class HackerNewsTrendMonitor:
    BASE_URL = "https://hacker-news.firebaseio.com/v0"
    
    async def get_top_stories(self, limit: int = 30) -> List[dict]:
        """Fetch top stories from Hacker News"""
        
        # Get top story IDs
        response = requests.get(f"{self.BASE_URL}/topstories.json")
        story_ids = response.json()[:limit]
        
        stories = []
        for story_id in story_ids:
            story_response = requests.get(
                f"{self.BASE_URL}/item/{story_id}.json"
            )
            story = story_response.json()
            
            if story and story.get("type") == "story":
                stories.append({
                    "title": story["title"],
                    "url": story.get("url"),
                    "score": story["score"],
                    "comments": story.get("descendants", 0),
                    "source": "hackernews",
                    "detected_at": datetime.now()
                })
        
        return stories
```

**Update Frequency**: Every 30 minutes

**Rate Limits**: No official limit (be respectful)

### 4. News API

**Breaking news and current events**

```python
from newsapi import NewsApiClient

class NewsAPIMonitor:
    def __init__(self, api_key):
        self.newsapi = NewsApiClient(api_key=api_key)
    
    async def get_top_headlines(
        self,
        category: str = "technology",
        country: str = "us"
    ) -> List[dict]:
        """Fetch top headlines"""
        
        response = self.newsapi.get_top_headlines(
            category=category,
            country=country,
            language="en",
            page_size=20
        )
        
        return [
            {
                "title": article["title"],
                "description": article["description"],
                "url": article["url"],
                "source": article["source"]["name"],
                "published_at": article["publishedAt"],
                "detected_at": datetime.now()
            }
            for article in response["articles"]
        ]
```

**Pricing**: Free tier (100 requests/day), Paid ($449/month for 500 requests/day)

**Update Frequency**: Every 1-2 hours

### 5. Google Trends

**Search trend analysis**

```python
from pytrends.request import TrendReq

class GoogleTrendsMonitor:
    def __init__(self):
        self.pytrends = TrendReq(hl='en-US', tz=360)
    
    async def get_trending_searches(self, country: str = "united_states") -> List[dict]:
        """Fetch trending searches"""
        
        trending = self.pytrends.trending_searches(pn=country)
        
        return [
            {
                "query": query,
                "source": "google_trends",
                "detected_at": datetime.now()
            }
            for query in trending[0].tolist()
        ]
```

**Update Frequency**: Every 1 hour

**Rate Limits**: Unofficial API, use sparingly

## Trend Processing Pipeline

### Data Collection

**Scheduled Task**:
```python
from celery import Celery
from celery.schedules import crontab

app = Celery('trend_engine')

@app.task
async def collect_trends():
    """Collect trends from all sources"""
    
    # Collect from all sources in parallel
    twitter_trends = await twitter_monitor.get_trending_topics()
    reddit_posts = await reddit_monitor.get_hot_posts(user_subreddits)
    hn_stories = await hn_monitor.get_top_stories()
    news_headlines = await news_monitor.get_top_headlines()
    google_trends = await google_trends_monitor.get_trending_searches()
    
    # Combine all trends
    all_trends = (
        twitter_trends + 
        reddit_posts + 
        hn_stories + 
        news_headlines + 
        google_trends
    )
    
    # Store in database
    await store_trends(all_trends)
    
    return len(all_trends)

# Schedule every 30 minutes
app.conf.beat_schedule = {
    'collect-trends': {
        'task': 'collect_trends',
        'schedule': crontab(minute='*/30')
    }
}
```

### Trend Clustering

**Group related topics**:
```python
from sklearn.cluster import DBSCAN
from sklearn.feature_extraction.text import TfidfVectorizer

class TrendClusterer:
    def cluster_trends(self, trends: List[dict]) -> List[List[dict]]:
        """Cluster similar trends together"""
        
        # Extract text
        texts = [
            f"{t.get('title', '')} {t.get('name', '')} {t.get('description', '')}"
            for t in trends
        ]
        
        # Vectorize
        vectorizer = TfidfVectorizer(max_features=100)
        vectors = vectorizer.fit_transform(texts)
        
        # Cluster
        clustering = DBSCAN(eps=0.5, min_samples=2, metric='cosine')
        labels = clustering.fit_predict(vectors)
        
        # Group by cluster
        clusters = {}
        for idx, label in enumerate(labels):
            if label not in clusters:
                clusters[label] = []
            clusters[label].append(trends[idx])
        
        return list(clusters.values())
```

### Relevance Scoring

**Score trends based on user profile**:
```python
class TrendRelevanceScorer:
    def score_trend(
        self,
        trend: dict,
        user_profile: dict
    ) -> float:
        """Calculate relevance score for a trend"""
        
        scores = {
            "topic_match": self.calculate_topic_match(trend, user_profile),
            "timeliness": self.calculate_timeliness(trend),
            "engagement_potential": self.predict_engagement(trend, user_profile),
            "source_credibility": self.score_source(trend["source"]),
            "novelty": self.calculate_novelty(trend, user_profile)
        }
        
        # Weighted average
        weights = {
            "topic_match": 0.35,
            "timeliness": 0.25,
            "engagement_potential": 0.20,
            "source_credibility": 0.10,
            "novelty": 0.10
        }
        
        final_score = sum(
            scores[key] * weights[key]
            for key in scores
        )
        
        return final_score
    
    def calculate_topic_match(self, trend: dict, user_profile: dict) -> float:
        """Calculate how well trend matches user's interests"""
        
        # Extract topics from trend
        trend_topics = self.extract_topics(trend)
        
        # Compare with user's topic preferences
        user_topics = user_profile["topic_preferences"]
        
        # Calculate overlap
        overlap = len(set(trend_topics) & set(user_topics.keys()))
        max_overlap = len(trend_topics)
        
        if max_overlap == 0:
            return 0.0
        
        return overlap / max_overlap
    
    def calculate_timeliness(self, trend: dict) -> float:
        """Score based on how recent/timely the trend is"""
        
        detected_at = trend["detected_at"]
        age_hours = (datetime.now() - detected_at).total_seconds() / 3600
        
        # Decay function: newer is better
        if age_hours < 1:
            return 1.0
        elif age_hours < 6:
            return 0.8
        elif age_hours < 24:
            return 0.5
        else:
            return 0.2
```

### Trend Filtering

**Remove irrelevant or inappropriate trends**:
```python
class TrendFilter:
    BLOCKED_KEYWORDS = [
        "nsfw", "explicit", "controversial_topic_1", "controversial_topic_2"
    ]
    
    def filter_trends(
        self,
        trends: List[dict],
        user_config: dict
    ) -> List[dict]:
        """Filter out unwanted trends"""
        
        filtered = []
        
        for trend in trends:
            # Check blocked keywords
            if self.contains_blocked_keywords(trend):
                continue
            
            # Check minimum score
            if trend.get("relevance_score", 0) < user_config.get("min_relevance", 0.5):
                continue
            
            # Check user's topic blacklist
            if self.matches_blacklist(trend, user_config.get("topic_blacklist", [])):
                continue
            
            filtered.append(trend)
        
        return filtered
```

## Trend Storage

### Database Schema

```sql
CREATE TABLE trends (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title TEXT NOT NULL,
    description TEXT,
    url TEXT,
    source VARCHAR(50) NOT NULL,
    source_score INTEGER,
    detected_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    metadata JSONB
);

CREATE TABLE user_trend_scores (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    trend_id UUID REFERENCES trends(id),
    relevance_score FLOAT NOT NULL,
    topic_match_score FLOAT,
    timeliness_score FLOAT,
    engagement_prediction FLOAT,
    calculated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_trends_detected_at ON trends(detected_at DESC);
CREATE INDEX idx_trends_source ON trends(source);
CREATE INDEX idx_user_trend_scores_user_id ON user_trend_scores(user_id);
CREATE INDEX idx_user_trend_scores_score ON user_trend_scores(relevance_score DESC);
```

## Trend Delivery

### API Endpoint

```python
from fastapi import APIRouter, Depends

router = APIRouter()

@router.get("/trends/relevant")
async def get_relevant_trends(
    user_id: str = Depends(get_current_user),
    limit: int = 10,
    min_score: float = 0.6
):
    """Get relevant trends for user"""
    
    trends = await db.fetch("""
        SELECT 
            t.*,
            uts.relevance_score,
            uts.engagement_prediction
        FROM trends t
        JOIN user_trend_scores uts ON t.id = uts.trend_id
        WHERE uts.user_id = $1
        AND uts.relevance_score >= $2
        AND t.detected_at > NOW() - INTERVAL '24 hours'
        ORDER BY uts.relevance_score DESC
        LIMIT $3
    """, user_id, min_score, limit)
    
    return trends
```

## Real-Time Monitoring

### WebSocket Stream

```python
from fastapi import WebSocket

@router.websocket("/trends/stream")
async def trend_stream(websocket: WebSocket, user_id: str):
    """Stream relevant trends in real-time"""
    
    await websocket.accept()
    
    try:
        while True:
            # Check for new trends every 30 seconds
            await asyncio.sleep(30)
            
            # Get latest trends
            new_trends = await get_new_trends_since_last_check(user_id)
            
            if new_trends:
                await websocket.send_json({
                    "type": "new_trends",
                    "trends": new_trends
                })
    
    except WebSocketDisconnect:
        pass
```

## Performance Optimization

### Caching Strategy

```python
from redis import Redis

class TrendCache:
    def __init__(self):
        self.redis = Redis()
        self.cache_ttl = 1800  # 30 minutes
    
    async def get_cached_trends(self, cache_key: str) -> List[dict]:
        """Get trends from cache"""
        
        cached = self.redis.get(cache_key)
        if cached:
            return json.loads(cached)
        return None
    
    async def cache_trends(self, cache_key: str, trends: List[dict]):
        """Cache trends"""
        
        self.redis.setex(
            cache_key,
            self.cache_ttl,
            json.dumps(trends)
        )
```

## Monitoring & Analytics

### Trend Performance Tracking

```python
async def track_trend_performance(trend_id: str, user_id: str):
    """Track if trend led to successful content"""
    
    # Check if user posted about this trend
    posted = await db.fetchval("""
        SELECT COUNT(*)
        FROM tweets
        WHERE user_id = $1
        AND trend_id = $2
    """, user_id, trend_id)
    
    if posted:
        # Get engagement
        engagement = await get_tweet_engagement(user_id, trend_id)
        
        # Update trend effectiveness
        await db.execute("""
            UPDATE user_trend_scores
            SET 
                was_used = TRUE,
                resulting_engagement = $1
            WHERE user_id = $2 AND trend_id = $3
        """, engagement, user_id, trend_id)
```

---

The Trend Engine provides timely, relevant content opportunities by monitoring multiple sources and intelligently filtering based on user interests and engagement potential.
