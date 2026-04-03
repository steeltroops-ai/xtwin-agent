# User Configuration Guide

## Overview

XTwin Agent is designed for easy setup and personalization. This guide walks through the complete configuration process from initial setup to advanced customization.

## Initial Setup

### 1. Account Creation

**Web Dashboard**:
```
https://xtwin.app/signup
```

**Required Information**:
- Email address
- Username (for your XTwin dashboard)
- Password

**Process**:
1. Visit signup page
2. Enter credentials
3. Verify email
4. Complete onboarding wizard

### 2. Twitter Account Connection

**OAuth Flow**:
1. Click "Connect Twitter Account"
2. Authorize XTwin Agent app
3. Grant required permissions:
   - Read tweets
   - Write tweets
   - Read followers
   - Read direct messages (optional)

**API Credentials** (Alternative for advanced users):
1. Create Twitter Developer Account
2. Create new app at developer.twitter.com
3. Generate API keys:
   - API Key
   - API Secret
   - Access Token
   - Access Token Secret
4. Enter credentials in XTwin dashboard

**Security**:
- All credentials encrypted at rest (AES-256)
- Stored in secure vault
- Never logged or exposed

### 3. Style Training

**Method 1: Twitter Archive Upload** (Recommended)

1. Request Twitter archive:
   - Go to Twitter Settings > Your Account > Download an archive
   - Wait for email (usually 24 hours)
   - Download ZIP file

2. Upload to XTwin:
   - Navigate to Dashboard > Style Training
   - Click "Upload Twitter Archive"
   - Select ZIP file
   - Wait for processing (5-15 minutes)

**Method 2: API Import**

1. Click "Import from Twitter API"
2. System fetches last 3,200 tweets
3. Processing begins automatically

**Method 3: Manual Samples**

1. Navigate to Style Training > Manual Entry
2. Paste 20-50 example tweets
3. System analyzes patterns

**What Gets Analyzed**:
- Writing style and tone
- Sentence structure
- Common phrases
- Topic preferences
- Emoji usage
- Hashtag patterns
- Engagement patterns

## Configuration Options

### Basic Settings

**Posting Frequency**:
```json
{
  "max_tweets_per_day": 6,
  "min_hours_between_tweets": 2.0,
  "preferred_posting_hours": [9, 12, 15, 18, 21],
  "skip_weekends": false
}
```

**Interaction Settings**:
```json
{
  "reply_to_mutuals_only": true,
  "max_replies_per_day": 10,
  "auto_like_mutuals": false,
  "max_likes_per_day": 20
}
```

**Content Preferences**:
```json
{
  "preferred_tones": ["reflective", "opinion", "informative"],
  "avoid_tones": ["promotional", "controversial"],
  "topics_whitelist": ["AI", "technology", "startups", "productivity"],
  "topics_blacklist": ["politics", "religion"],
  "include_images": true,
  "image_frequency": 0.4
}
```

### Advanced Settings

**Style Customization**:
```json
{
  "style_profile": {
    "target_length": 180,
    "length_variance": 50,
    "emoji_frequency": "rare",
    "hashtag_frequency": "occasional",
    "punctuation_style": "minimal",
    "capitalization": "standard",
    "sentence_structure": "short_punchy"
  }
}
```

**Tone Distribution**:
```json
{
  "tone_weights": {
    "reflective": 0.35,
    "opinion": 0.30,
    "informative": 0.20,
    "humorous": 0.10,
    "contrarian": 0.05
  }
}
```

**Visual Style**:
```json
{
  "visual_style": "tech_minimal",
  "image_provider": "dalle",
  "style_modifiers": "clean, modern, futuristic",
  "color_palette": ["#000000", "#FFFFFF", "#0066FF"],
  "include_animations": false
}
```

**Trend Monitoring**:
```json
{
  "monitor_trends": true,
  "trend_sources": ["twitter", "reddit", "hackernews", "news"],
  "trend_relevance_threshold": 0.6,
  "react_to_breaking_news": true,
  "subreddits": ["technology", "programming", "MachineLearning"]
}
```

**Safety Settings**:
```json
{
  "content_safety_level": "moderate",
  "avoid_controversial_topics": true,
  "require_approval_for": ["mentions", "threads"],
  "auto_delete_low_performing": false,
  "engagement_threshold_for_deletion": 0.01
}
```

## Configuration Interface

### Web Dashboard

**Navigation**:
```
Dashboard
├── Overview (stats and recent activity)
├── Configuration
│   ├── Basic Settings
│   ├── Style & Tone
│   ├── Content Preferences
│   ├── Interaction Rules
│   └── Advanced Options
├── Style Training
│   ├── Upload Archive
│   ├── View Samples
│   └── Retrain Model
├── Content Queue
│   ├── Scheduled Posts
│   ├── Drafts
│   └── History
├── Analytics
│   ├── Engagement Metrics
│   ├── Growth Tracking
│   └── Performance Reports
└── Settings
    ├── Account
    ├── Billing
    └── API Access
```

### Configuration API

**For programmatic access**:

```python
import requests

API_BASE = "https://api.xtwin.app/v1"
API_KEY = "your_api_key"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# Get current config
response = requests.get(
    f"{API_BASE}/users/me/config",
    headers=headers
)
config = response.json()

# Update config
new_config = {
    "max_tweets_per_day": 8,
    "preferred_tones": ["reflective", "analytical"]
}

response = requests.put(
    f"{API_BASE}/users/me/config",
    headers=headers,
    json=new_config
)
```

### CLI Tool

**Installation**:
```bash
pip install xtwin-cli
```

**Usage**:
```bash
# Login
xtwin login

# View config
xtwin config show

# Update setting
xtwin config set max_tweets_per_day 8

# Upload archive
xtwin style upload twitter-archive.zip

# View queue
xtwin queue list

# Approve pending tweet
xtwin queue approve <tweet_id>
```

## Personalization Workflows

### Scenario 1: Tech Founder

```json
{
  "max_tweets_per_day": 6,
  "preferred_tones": ["opinion", "reflective", "informative"],
  "topics_whitelist": ["startups", "AI", "product", "leadership"],
  "style_profile": {
    "target_length": 200,
    "sentence_structure": "short_punchy",
    "emoji_frequency": "rare"
  },
  "reply_to_mutuals_only": true,
  "include_images": true,
  "image_frequency": 0.3,
  "visual_style": "tech_minimal"
}
```

### Scenario 2: AI Researcher

```json
{
  "max_tweets_per_day": 4,
  "preferred_tones": ["informative", "analytical", "reflective"],
  "topics_whitelist": ["machine learning", "AI research", "papers", "models"],
  "style_profile": {
    "target_length": 240,
    "sentence_structure": "detailed",
    "emoji_frequency": "never"
  },
  "reply_to_mutuals_only": true,
  "include_images": true,
  "image_frequency": 0.5,
  "visual_style": "data_viz"
}
```

### Scenario 3: Content Creator

```json
{
  "max_tweets_per_day": 8,
  "preferred_tones": ["humorous", "conversational", "inspirational"],
  "topics_whitelist": ["productivity", "creativity", "lifestyle", "tech"],
  "style_profile": {
    "target_length": 150,
    "sentence_structure": "casual",
    "emoji_frequency": "frequent"
  },
  "reply_to_mutuals_only": false,
  "max_replies_per_day": 20,
  "include_images": true,
  "image_frequency": 0.6,
  "visual_style": "vibrant"
}
```

## Multi-Account Management

**For users managing multiple personas**:

```json
{
  "accounts": [
    {
      "id": "account_1",
      "name": "Professional Account",
      "twitter_username": "@professional",
      "config": { /* config here */ }
    },
    {
      "id": "account_2",
      "name": "Personal Account",
      "twitter_username": "@personal",
      "config": { /* config here */ }
    }
  ]
}
```

**Switch between accounts**:
```bash
xtwin account switch professional
```

## Content Approval Workflows

### Auto-Approval Mode

**Fully autonomous** (default after training):
- All content posted automatically
- No human review required
- Best for consistent, trained agents

### Review Mode

**Human-in-the-loop**:
```json
{
  "approval_mode": "review",
  "require_approval_for": {
    "all_tweets": false,
    "replies": true,
    "mentions": true,
    "threads": true,
    "controversial_topics": true
  },
  "approval_timeout": 3600,
  "fallback_action": "skip"
}
```

**Approval Interface**:
- Email notifications
- Dashboard review queue
- Mobile app (future)
- Slack integration (future)

### Hybrid Mode

**Smart approval**:
```json
{
  "approval_mode": "smart",
  "auto_approve_if": {
    "quality_score": 0.85,
    "engagement_prediction": 0.05,
    "safety_score": 0.95
  }
}
```

## Testing & Validation

### Dry Run Mode

**Test without posting**:
```json
{
  "dry_run_mode": true,
  "dry_run_duration_days": 7
}
```

**What happens**:
- Content generated normally
- Nothing posted to Twitter
- Review generated content in dashboard
- Adjust configuration based on results

### A/B Testing

**Test different configurations**:
```json
{
  "ab_test": {
    "enabled": true,
    "variants": [
      {
        "name": "variant_a",
        "weight": 0.5,
        "config": { /* config A */ }
      },
      {
        "name": "variant_b",
        "weight": 0.5,
        "config": { /* config B */ }
      }
    ],
    "duration_days": 14,
    "metric": "engagement_rate"
  }
}
```

## Configuration Best Practices

### Start Conservative

**Week 1**:
- 2-3 tweets per day
- Reply to mutuals only
- Review mode enabled
- Monitor closely

**Week 2-4**:
- Increase to 4-6 tweets per day
- Enable smart approval
- Adjust based on feedback

**Month 2+**:
- Full auto-approval
- Optimize based on analytics
- Fine-tune style

### Gradual Ramp-Up

**Avoid sudden changes**:
- Twitter algorithms detect unusual activity
- Gradual increase appears more natural
- Reduces risk of account restrictions

### Regular Review

**Monthly tasks**:
- Review analytics
- Update topic preferences
- Retrain style model with new data
- Adjust posting frequency
- Update mutual list

## Troubleshooting

### Low Engagement

**Possible fixes**:
- Increase image frequency
- Adjust posting times
- Broaden topic whitelist
- Increase tone variety
- Review and update style samples

### Content Doesn't Sound Like You

**Solutions**:
- Upload more training data
- Manually add example tweets
- Adjust tone distribution
- Update style profile settings
- Retrain model

### Too Many/Few Posts

**Adjust**:
- `max_tweets_per_day`
- `min_hours_between_tweets`
- `preferred_posting_hours`
- Trend reactivity settings

### Getting Restricted by Twitter

**Immediate actions**:
- Reduce posting frequency
- Increase time between actions
- Disable auto-replies temporarily
- Review content for policy violations
- Contact support

## Support & Resources

**Documentation**: https://docs.xtwin.app
**Community**: https://community.xtwin.app
**Support**: support@xtwin.app
**Status**: https://status.xtwin.app

---

Proper configuration ensures your XTwin Agent authentically represents you while maintaining account safety and maximizing engagement.
