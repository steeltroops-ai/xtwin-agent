# XTwin Agent API Endpoints

Complete reference for all API endpoints.

## Base URL

```
http://localhost:8000/v1
```

## Authentication

All endpoints (except `/auth/register` and `/auth/login`) require JWT authentication.

**Header**:
```
Authorization: Bearer <access_token>
```

---

## Authentication Endpoints

### Register User
```http
POST /auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "username": "username",
  "password": "securepassword"
}
```

### Login
```http
POST /auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword"
}
```

### Refresh Token
```http
POST /auth/refresh
Content-Type: application/json

{
  "refresh_token": "your_refresh_token"
}
```

### Get Current User
```http
GET /auth/me
Authorization: Bearer <token>
```

### Change Password
```http
POST /auth/change-password
Authorization: Bearer <token>
Content-Type: application/json

{
  "current_password": "oldpassword",
  "new_password": "newpassword"
}
```

### Logout
```http
POST /auth/logout
Authorization: Bearer <token>
```

---

## User Configuration Endpoints

### Get User Config
```http
GET /config/me
Authorization: Bearer <token>
```

### Update User Config
```http
PATCH /config/me
Authorization: Bearer <token>
Content-Type: application/json

{
  "posting_frequency": "high",
  "auto_post_enabled": true,
  "preferred_topics": ["ai", "tech", "startups"]
}
```

### Reset Config to Defaults
```http
POST /config/me/reset
Authorization: Bearer <token>
```

---

## Tweet Management Endpoints

### Create Tweet
```http
POST /tweets
Authorization: Bearer <token>
Content-Type: application/json

{
  "content": "Your tweet content here",
  "tone": "informative",
  "topics": ["ai", "tech"]
}
```

### List Tweets
```http
GET /tweets?status=draft&page=1&page_size=20
Authorization: Bearer <token>
```

### Get Tweet Statistics
```http
GET /tweets/stats
Authorization: Bearer <token>
```

### Get Specific Tweet
```http
GET /tweets/{tweet_id}
Authorization: Bearer <token>
```

### Update Tweet
```http
PATCH /tweets/{tweet_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "content": "Updated content",
  "status": "approved"
}
```

### Delete Tweet
```http
DELETE /tweets/{tweet_id}
Authorization: Bearer <token>
```

### Approve Tweet for Posting
```http
POST /tweets/{tweet_id}/approve
Authorization: Bearer <token>
```

---

## Style Learning Endpoints

### Add Style Sample
```http
POST /style/samples
Authorization: Bearer <token>
Content-Type: application/json

{
  "text": "Example of your writing style",
  "tone": "casual",
  "topics": ["tech"]
}
```

### Add Multiple Samples
```http
POST /style/samples/batch
Authorization: Bearer <token>
Content-Type: application/json

{
  "samples": [
    {
      "text": "Sample 1",
      "tone": "casual",
      "topics": ["tech"]
    },
    {
      "text": "Sample 2",
      "tone": "professional",
      "topics": ["business"]
    }
  ]
}
```

### List Style Samples
```http
GET /style/samples?page=1&page_size=20
Authorization: Bearer <token>
```

### Get Specific Sample
```http
GET /style/samples/{sample_id}
Authorization: Bearer <token>
```

### Delete Sample
```http
DELETE /style/samples/{sample_id}
Authorization: Bearer <token>
```

### Find Similar Samples
```http
POST /style/samples/similar
Authorization: Bearer <token>
Content-Type: application/json

{
  "text": "Find samples similar to this",
  "limit": 5
}
```

### Get Style Profile
```http
GET /style/profile
Authorization: Bearer <token>
```

---

## Content Generation Endpoints

### Generate Single Tweet
```http
POST /generate/tweet
Authorization: Bearer <token>
Content-Type: application/json

{
  "topic": "AI developments",
  "tone": "informative",
  "use_style": true
}
```

### Generate Multiple Tweets
```http
POST /generate/tweets/batch
Authorization: Bearer <token>
Content-Type: application/json

{
  "topics": ["AI", "startups", "productivity"],
  "count": 3,
  "use_style": true
}
```

### Generate Reply
```http
POST /generate/reply
Authorization: Bearer <token>
Content-Type: application/json

{
  "original_tweet": "Original tweet content",
  "context": "Additional context",
  "tone": "friendly"
}
```

### Improve Tweet
```http
POST /generate/improve
Authorization: Bearer <token>
Content-Type: application/json

{
  "content": "Tweet to improve",
  "improvement_type": "engagement"
}
```

### Generate Thread
```http
POST /generate/thread
Authorization: Bearer <token>
Content-Type: application/json

{
  "topic": "Thread topic",
  "num_tweets": 5,
  "use_style": true
}
```

---

## Trend Monitoring Endpoints

### Create/Update Trend
```http
POST /trends
Authorization: Bearer <token>
Content-Type: application/json

{
  "topic": "AI Revolution",
  "source": "twitter",
  "description": "Latest AI developments",
  "url": "https://twitter.com/trending/ai",
  "volume": 10000,
  "velocity": 0.8,
  "global_score": 0.9,
  "category": "technology",
  "tags": "ai,ml,tech"
}
```

### Get Trend
```http
GET /trends/{trend_id}
Authorization: Bearer <token>
```

### Update Trend
```http
PATCH /trends/{trend_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "volume": 15000,
  "velocity": 0.95,
  "global_score": 0.92
}
```

### Score Trend for User
```http
POST /trends/{trend_id}/score
Authorization: Bearer <token>
```

### Get Relevant Trends
```http
GET /trends/relevant/me?min_score=0.5&page=1&page_size=20
Authorization: Bearer <token>
```

### Update User Trend Score
```http
PATCH /trends/{trend_id}/score
Authorization: Bearer <token>
Content-Type: application/json

{
  "is_dismissed": true,
  "is_bookmarked": false,
  "content_generated": true
}
```

---

## Posting Automation Endpoints

### Connect Twitter Account
```http
POST /posting/twitter/connect
Authorization: Bearer <token>
Content-Type: application/json

{
  "api_key": "your_twitter_api_key",
  "api_secret": "your_twitter_api_secret",
  "access_token": "your_access_token",
  "access_token_secret": "your_access_token_secret"
}
```

### Get Twitter Connection Status
```http
GET /posting/twitter/status
Authorization: Bearer <token>
```

### Disconnect Twitter
```http
POST /posting/twitter/disconnect
Authorization: Bearer <token>
```

### Post Tweet Immediately
```http
POST /posting/post-now
Authorization: Bearer <token>
Content-Type: application/json

{
  "tweet_id": 123
}
```

---

## Response Formats

### Success Response
```json
{
  "id": 1,
  "field": "value",
  "created_at": "2026-03-10T12:00:00Z"
}
```

### Error Response
```json
{
  "detail": "Error message"
}
```

### Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "field"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

---

## Status Codes

- `200 OK` - Successful GET, PATCH, DELETE
- `201 Created` - Successful POST
- `400 Bad Request` - Validation error
- `401 Unauthorized` - Missing or invalid token
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

---

## Rate Limits

Currently no rate limits enforced. Will be added in future updates.

---

## Pagination

List endpoints support pagination:

**Query Parameters**:
- `page` - Page number (default: 1)
- `page_size` - Items per page (default: 20, max: 100)

**Response**:
```json
{
  "items": [...],
  "total": 100,
  "page": 1,
  "page_size": 20
}
```

---

**Last Updated**: 2026-03-10
**API Version**: v1
**Total Endpoints**: 37
