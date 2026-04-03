# Security & Rate Limits

## Overview

XTwin Agent is designed with security and platform compliance as top priorities. This document covers security measures, rate limiting strategies, and anti-spam protections to ensure safe, sustainable operation.

## Security Architecture

### Authentication & Authorization

**Multi-Layer Security**:
1. User authentication (JWT tokens)
2. Twitter OAuth 1.0a
3. API key management
4. Role-based access control

**JWT Implementation**:
```python
from jose import JWTError, jwt
from datetime import datetime, timedelta

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None
```

### Credential Storage

**Encryption at Rest**:
```python
from cryptography.fernet import Fernet
import base64

class CredentialManager:
    def __init__(self):
        key = os.getenv("DATABASE_ENCRYPTION_KEY")
        self.cipher = Fernet(base64.urlsafe_b64encode(key.encode()[:32]))
    
    def encrypt_credential(self, credential: str) -> str:
        """Encrypt sensitive credential"""
        return self.cipher.encrypt(credential.encode()).decode()
    
    def decrypt_credential(self, encrypted: str) -> str:
        """Decrypt credential for use"""
        return self.cipher.decrypt(encrypted.encode()).decode()
    
    async def store_twitter_credentials(
        self,
        user_id: str,
        api_key: str,
        api_secret: str,
        access_token: str,
        access_secret: str
    ):
        """Store encrypted Twitter credentials"""
        await db.execute("""
            INSERT INTO user_credentials 
            (user_id, api_key_encrypted, api_secret_encrypted, 
             access_token_encrypted, access_secret_encrypted)
            VALUES ($1, $2, $3, $4, $5)
        """, user_id,
            self.encrypt_credential(api_key),
            self.encrypt_credential(api_secret),
            self.encrypt_credential(access_token),
            self.encrypt_credential(access_secret)
        )
```

**Key Management**:
- Encryption keys stored in environment variables or secrets manager
- Keys rotated every 90 days
- Old keys retained for decryption during rotation period
- Never logged or exposed in error messages

### API Security

**Rate Limiting**:
```python
from fastapi import HTTPException
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.get("/api/v1/tweets")
@limiter.limit("100/hour")
async def get_tweets(request: Request):
    """Rate-limited endpoint"""
    pass
```

**CORS Configuration**:
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://xtwin.app"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)
```

**Input Validation**:
```python
from pydantic import BaseModel, validator

class TweetConfig(BaseModel):
    max_tweets_per_day: int
    topics_whitelist: List[str]
    
    @validator('max_tweets_per_day')
    def validate_tweet_limit(cls, v):
        if v < 1 or v > 50:
            raise ValueError('max_tweets_per_day must be between 1 and 50')
        return v
    
    @validator('topics_whitelist')
    def validate_topics(cls, v):
        if len(v) > 100:
            raise ValueError('Maximum 100 topics allowed')
        return v
```

## Twitter Rate Limits

### Platform Limits (2026)

**Free Tier**:
- Tweet creation: 300 per 3 hours
- User lookup: 300 per 15 minutes
- Timeline: 180 per 15 minutes
- Search: 180 per 15 minutes

**Basic Tier ($100/month)**:
- Tweet creation: 10,000 per month
- Better rate limits across endpoints
- Recommended for production use

**Pro Tier ($5,000/month)**:
- Tweet creation: 1,000,000 per month
- Enterprise-grade limits

### XTwin Agent Limits

**Conservative Defaults** (well below Twitter limits):

```python
DEFAULT_LIMITS = {
    # Posting limits
    "max_tweets_per_day": 6,
    "max_tweets_per_hour": 2,
    "min_seconds_between_tweets": 7200,  # 2 hours
    
    # Interaction limits
    "max_replies_per_day": 10,
    "max_replies_per_hour": 3,
    "max_likes_per_day": 20,
    "max_likes_per_hour": 5,
    "max_follows_per_day": 5,
    "max_unfollows_per_day": 5,
    
    # Content limits
    "max_queue_size": 50,
    "max_draft_age_hours": 48,
    
    # Safety limits
    "max_failed_posts_before_pause": 3,
    "pause_duration_minutes": 60,
    "max_identical_content_per_week": 0  # No duplicates
}
```

### Rate Limit Implementation

```python
class RateLimiter:
    def __init__(self, redis_client):
        self.redis = redis_client
    
    async def check_limit(
        self,
        user_id: str,
        action: str,
        limit: int,
        window_seconds: int
    ) -> bool:
        """Check if action is within rate limit"""
        key = f"rate_limit:{user_id}:{action}"
        
        # Get current count
        current = await self.redis.get(key)
        
        if current is None:
            # First action in window
            await self.redis.setex(key, window_seconds, 1)
            return True
        
        current = int(current)
        
        if current >= limit:
            # Limit exceeded
            ttl = await self.redis.ttl(key)
            raise RateLimitExceeded(
                f"Rate limit exceeded for {action}. "
                f"Try again in {ttl} seconds."
            )
        
        # Increment counter
        await self.redis.incr(key)
        return True
    
    async def get_remaining(
        self,
        user_id: str,
        action: str,
        limit: int
    ) -> int:
        """Get remaining actions in current window"""
        key = f"rate_limit:{user_id}:{action}"
        current = await self.redis.get(key)
        
        if current is None:
            return limit
        
        return max(0, limit - int(current))
```

### Adaptive Rate Limiting

**Adjust based on account age and behavior**:

```python
class AdaptiveRateLimiter:
    def get_limits_for_user(self, user: dict) -> dict:
        """Calculate rate limits based on user profile"""
        
        base_limits = DEFAULT_LIMITS.copy()
        
        # Account age factor
        account_age_days = (datetime.now() - user['created_at']).days
        
        if account_age_days < 7:
            # New accounts: very conservative
            multiplier = 0.5
        elif account_age_days < 30:
            # First month: conservative
            multiplier = 0.75
        elif account_age_days < 90:
            # First 3 months: gradually increase
            multiplier = 0.9
        else:
            # Established accounts: full limits
            multiplier = 1.0
        
        # Trust score factor
        trust_score = self.calculate_trust_score(user)
        multiplier *= trust_score
        
        # Apply multiplier
        for key in base_limits:
            if key.startswith('max_'):
                base_limits[key] = int(base_limits[key] * multiplier)
        
        return base_limits
    
    def calculate_trust_score(self, user: dict) -> float:
        """Calculate trust score (0.5 to 1.0)"""
        score = 1.0
        
        # Reduce for violations
        if user.get('violations', 0) > 0:
            score -= 0.1 * user['violations']
        
        # Reduce for low engagement
        avg_engagement = user.get('avg_engagement_rate', 0)
        if avg_engagement < 0.01:
            score -= 0.1
        
        # Increase for good behavior
        if user.get('days_without_violation', 0) > 30:
            score += 0.1
        
        return max(0.5, min(1.0, score))
```

## Anti-Spam Measures

### Content Deduplication

**Prevent posting identical content**:

```python
import hashlib

class ContentDeduplicator:
    async def check_duplicate(
        self,
        user_id: str,
        content: str,
        window_days: int = 30
    ) -> bool:
        """Check if content is duplicate"""
        
        # Generate content hash
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        
        # Check recent tweets
        duplicate = await db.fetchval("""
            SELECT EXISTS(
                SELECT 1 FROM tweets
                WHERE user_id = $1
                AND content_hash = $2
                AND posted_at > NOW() - INTERVAL '%s days'
            )
        """, user_id, content_hash, window_days)
        
        return duplicate
    
    async def check_similarity(
        self,
        user_id: str,
        content: str,
        threshold: float = 0.9
    ) -> bool:
        """Check if content is too similar to recent tweets"""
        
        # Get recent tweets
        recent = await db.fetch("""
            SELECT content FROM tweets
            WHERE user_id = $1
            AND posted_at > NOW() - INTERVAL '7 days'
        """, user_id)
        
        # Calculate similarity
        for tweet in recent:
            similarity = self.calculate_similarity(content, tweet['content'])
            if similarity > threshold:
                return True
        
        return False
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate text similarity using Levenshtein distance"""
        from difflib import SequenceMatcher
        return SequenceMatcher(None, text1, text2).ratio()
```

### Behavior Randomization

**Add human-like randomness**:

```python
import random

class BehaviorRandomizer:
    def add_posting_delay(self, base_delay_seconds: int) -> int:
        """Add random delay to posting"""
        # Random variation: ±20%
        variation = random.uniform(0.8, 1.2)
        delay = int(base_delay_seconds * variation)
        
        # Additional random jitter: 0-300 seconds
        jitter = random.randint(0, 300)
        
        return delay + jitter
    
    def should_skip_post(self, probability: float = 0.1) -> bool:
        """Randomly skip a scheduled post"""
        return random.random() < probability
    
    def vary_content_length(self, target_length: int) -> int:
        """Add variation to content length"""
        variation = random.uniform(0.85, 1.15)
        return int(target_length * variation)
```

### Spam Detection

**Monitor for spam patterns**:

```python
class SpamDetector:
    SPAM_INDICATORS = {
        "excessive_hashtags": 5,
        "excessive_mentions": 5,
        "excessive_urls": 3,
        "all_caps_ratio": 0.5,
        "repeated_characters": 4
    }
    
    def detect_spam(self, content: str) -> dict:
        """Detect spam indicators in content"""
        
        indicators = {
            "hashtag_count": content.count("#"),
            "mention_count": content.count("@"),
            "url_count": len(re.findall(r'http\S+', content)),
            "caps_ratio": sum(1 for c in content if c.isupper()) / len(content),
            "repeated_chars": self.count_repeated_characters(content)
        }
        
        spam_score = 0
        flags = []
        
        if indicators["hashtag_count"] > self.SPAM_INDICATORS["excessive_hashtags"]:
            spam_score += 0.3
            flags.append("excessive_hashtags")
        
        if indicators["mention_count"] > self.SPAM_INDICATORS["excessive_mentions"]:
            spam_score += 0.3
            flags.append("excessive_mentions")
        
        if indicators["url_count"] > self.SPAM_INDICATORS["excessive_urls"]:
            spam_score += 0.2
            flags.append("excessive_urls")
        
        if indicators["caps_ratio"] > self.SPAM_INDICATORS["all_caps_ratio"]:
            spam_score += 0.2
            flags.append("excessive_caps")
        
        return {
            "is_spam": spam_score > 0.5,
            "spam_score": spam_score,
            "flags": flags,
            "indicators": indicators
        }
    
    def count_repeated_characters(self, text: str) -> int:
        """Count sequences of repeated characters"""
        count = 0
        for i in range(len(text) - 3):
            if text[i] == text[i+1] == text[i+2] == text[i+3]:
                count += 1
        return count
```

## Content Safety

### Profanity Filter

```python
from better_profanity import profanity

class ContentSafetyFilter:
    def __init__(self):
        profanity.load_censor_words()
    
    def check_profanity(self, content: str) -> bool:
        """Check for profanity"""
        return profanity.contains_profanity(content)
    
    def censor_content(self, content: str) -> str:
        """Censor profanity if needed"""
        return profanity.censor(content)
```

### Controversial Topic Detection

```python
class TopicSafetyChecker:
    SENSITIVE_TOPICS = [
        "politics", "religion", "controversial_figure_1",
        "sensitive_event_1", "adult_content"
    ]
    
    async def check_topic_safety(
        self,
        content: str,
        user_config: dict
    ) -> dict:
        """Check if content touches sensitive topics"""
        
        # Use LLM for classification
        prompt = f"""
        Classify if this tweet discusses any sensitive topics:
        {', '.join(self.SENSITIVE_TOPICS)}
        
        Tweet: "{content}"
        
        Output JSON: {{"has_sensitive_topic": bool, "topics": []}}
        """
        
        response = await llm.generate(prompt)
        result = json.loads(response)
        
        # Check against user's blacklist
        user_blacklist = user_config.get('topics_blacklist', [])
        for topic in result['topics']:
            if topic in user_blacklist:
                result['blocked'] = True
                result['reason'] = f"Topic '{topic}' in user blacklist"
                break
        
        return result
```

## Monitoring & Alerts

### Anomaly Detection

```python
class AnomalyDetector:
    async def detect_unusual_activity(self, user_id: str) -> dict:
        """Detect unusual posting patterns"""
        
        # Get recent activity
        recent_activity = await db.fetch("""
            SELECT 
                DATE(posted_at) as date,
                COUNT(*) as tweet_count
            FROM tweets
            WHERE user_id = $1
            AND posted_at > NOW() - INTERVAL '30 days'
            GROUP BY DATE(posted_at)
        """, user_id)
        
        # Calculate statistics
        counts = [row['tweet_count'] for row in recent_activity]
        mean = np.mean(counts)
        std = np.std(counts)
        
        # Check today's activity
        today_count = await db.fetchval("""
            SELECT COUNT(*) FROM tweets
            WHERE user_id = $1
            AND DATE(posted_at) = CURRENT_DATE
        """, user_id)
        
        # Detect anomaly (>2 standard deviations)
        is_anomaly = abs(today_count - mean) > (2 * std)
        
        return {
            "is_anomaly": is_anomaly,
            "today_count": today_count,
            "expected_range": (mean - 2*std, mean + 2*std),
            "severity": "high" if is_anomaly else "normal"
        }
```

### Alert System

```python
class AlertSystem:
    async def send_alert(
        self,
        user_id: str,
        alert_type: str,
        message: str,
        severity: str = "warning"
    ):
        """Send alert to user"""
        
        # Log alert
        await db.execute("""
            INSERT INTO alerts (user_id, type, message, severity)
            VALUES ($1, $2, $3, $4)
        """, user_id, alert_type, message, severity)
        
        # Send email if critical
        if severity == "critical":
            await self.send_email_alert(user_id, message)
        
        # Pause agent if needed
        if alert_type == "rate_limit_exceeded":
            await self.pause_agent(user_id, duration_minutes=60)
```

## Compliance

### GDPR Compliance

**Data Rights**:
- Right to access: API endpoint for data export
- Right to deletion: Complete data removal
- Right to portability: JSON export format

```python
@router.get("/api/v1/users/me/data-export")
async def export_user_data(user_id: str = Depends(get_current_user)):
    """Export all user data (GDPR compliance)"""
    
    data = {
        "user": await get_user_data(user_id),
        "tweets": await get_user_tweets(user_id),
        "interactions": await get_user_interactions(user_id),
        "config": await get_user_config(user_id),
        "analytics": await get_user_analytics(user_id)
    }
    
    return data

@router.delete("/api/v1/users/me")
async def delete_user_account(user_id: str = Depends(get_current_user)):
    """Delete user account and all data"""
    
    # Delete all user data
    await db.execute("DELETE FROM users WHERE id = $1", user_id)
    
    # Data cascade deletes via foreign keys
    
    return {"message": "Account deleted successfully"}
```

### Twitter Terms of Service

**Compliance Measures**:
- Respect rate limits
- No spam or manipulation
- Proper attribution
- User consent required
- Transparent automation disclosure

## Security Best Practices

### Checklist

- [ ] All credentials encrypted at rest
- [ ] TLS 1.3 for all connections
- [ ] Rate limiting on all endpoints
- [ ] Input validation on all user inputs
- [ ] SQL injection prevention (parameterized queries)
- [ ] XSS prevention (output encoding)
- [ ] CSRF protection
- [ ] Regular security audits
- [ ] Dependency vulnerability scanning
- [ ] Secrets rotation policy
- [ ] Incident response plan
- [ ] Regular backups
- [ ] Monitoring and alerting
- [ ] Compliance documentation

---

This security framework ensures XTwin Agent operates safely, respects platform limits, and maintains user trust while avoiding spam behavior and account restrictions.
