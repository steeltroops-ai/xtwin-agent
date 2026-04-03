# XTwin Agent - Autonomous Twitter AI Agent

> Transform your Twitter presence with an AI-powered digital twin that posts, replies, and engages authentically 24/7.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![React 18.3+](https://img.shields.io/badge/react-18.3+-61DAFB.svg)](https://reactjs.org/)
[![TypeScript](https://img.shields.io/badge/typescript-5.0+-3178C6.svg)](https://www.typescriptlang.org/)

## Overview

XTwin Agent is an autonomous AI system that operates as your digital twin on Twitter (X). Unlike simple scheduling bots, it's a sophisticated multi-agent system that:

- ✅ **Learns your writing style** from historical tweets
- ✅ **Generates authentic content** that sounds like you
- ✅ **Monitors trends** and reacts to relevant topics
- ✅ **Creates visual content** with AI-generated images
- ✅ **Engages selectively** with your mutuals
- ✅ **Optimizes for engagement** based on performance data
- ✅ **Operates 24/7** with built-in safety measures

## Key Features

### 🎯 Authentic Voice Cloning
- Trains on your tweet history using RAG (Retrieval-Augmented Generation)
- Maintains consistent tone, style, and personality
- Adapts to different topics while staying authentic

### 🤖 Multi-Agent Intelligence
- **Research Agent**: Discovers trending topics
- **Writing Agent**: Generates tweet drafts
- **Editor Agent**: Reviews and refines content
- **Reply Agent**: Handles interactions
- **Decision Agent**: Optimizes posting strategy

### 🎨 Visual Content Creation
- AI image generation (DALL-E 3 / Stable Diffusion)
- Stock photo sourcing (Unsplash, Pexels)
- Curated asset libraries
- Animated GIFs and videos

### 📊 Trend Monitoring
- Twitter trending topics
- Reddit hot posts
- Hacker News front page
- News API integration
- Google Trends analysis

### 🛡️ Safety & Compliance
- Conservative rate limiting
- Anti-spam detection
- Content safety filters
- Twitter ToS compliance
- GDPR compliant

### 📈 Analytics & Optimization
- Engagement tracking
- Performance analytics
- A/B testing framework
- Continuous learning

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        External Data Sources                     │
│  Twitter API │ Reddit API │ HN API │ News API │ Google Trends   │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                      AI Orchestration Layer                      │
│                    (LangGraph Multi-Agent System)                │
│  Research → Writing → Editor → Image Generator → Decision        │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                        Application Layer                         │
│              FastAPI Backend + React Frontend                    │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                          Storage Layer                           │
│  PostgreSQL (pgvector) │ Redis Cache │ Object Storage (S3)      │
└─────────────────────────────────────────────────────────────────┘
```

## Tech Stack

### Backend
- **Python 3.11+** - Core language
- **FastAPI** - Web framework
- **LangGraph** - Multi-agent orchestration
- **PostgreSQL + pgvector** - Database with vector search
- **Redis** - Caching and task queue
- **Celery** - Background task processing
- **OpenAI GPT-4** - Language model
- **Tweepy** - Twitter API integration

### Frontend
- **React 18.3+** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool
- **TanStack Query** - Data fetching
- **Zustand** - State management
- **shadcn/ui** - Component library
- **Tailwind CSS** - Styling
- **Recharts** - Data visualization

### Infrastructure
- **Docker** - Containerization
- **Fly.io / AWS / Railway** - Hosting options
- **GitHub Actions** - CI/CD
- **Sentry** - Error tracking

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- Docker Desktop
- OpenAI API key
- Twitter Developer account

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/xtwin-agent.git
cd xtwin-agent
```

2. **Backend setup**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your API keys
```

4. **Start services**
```bash
docker-compose up -d postgres redis
```

5. **Run migrations**
```bash
alembic upgrade head
```

6. **Start backend**
```bash
uvicorn app.main:app --reload
```

7. **Frontend setup** (new terminal)
```bash
cd frontend
npm install
npm run dev
```

8. **Start workers** (new terminal)
```bash
cd backend
celery -A app.tasks worker --loglevel=info
```

9. **Start scheduler** (new terminal)
```bash
cd backend
celery -A app.tasks beat --loglevel=info
```

Visit `http://localhost:3000` to access the dashboard.

## Documentation

Comprehensive documentation is available in the `/docs` folder:

- **[System Overview](docs/system-overview.md)** - High-level system explanation
- **[Architecture](docs/architecture.md)** - Detailed system architecture
- **[Tech Stack](docs/tech-stack.md)** - Technology choices and rationale
- **[Agent Design](docs/agent-design.md)** - AI agent architecture
- **[Content Engine](docs/content-engine.md)** - Tweet generation system
- **[Image Engine](docs/image-engine.md)** - Visual content creation
- **[Trend Engine](docs/trend-engine.md)** - Trend monitoring system
- **[Memory System](docs/memory-system.md)** - Data storage and retrieval
- **[User Configuration](docs/user-config.md)** - Setup and personalization
- **[Deployment](docs/deployment.md)** - Production deployment guide
- **[Security & Limits](docs/security-and-limits.md)** - Safety measures
- **[Frontend Dashboard](docs/frontend-dashboard.md)** - UI implementation
- **[Implementation Guide](docs/implementation-guide.md)** - Step-by-step build guide
- **[Roadmap](docs/roadmap.md)** - Development phases and future plans

## Configuration

### Basic Settings

```json
{
  "max_tweets_per_day": 6,
  "min_hours_between_tweets": 2.0,
  "reply_to_mutuals_only": true,
  "max_replies_per_day": 10,
  "include_images": true,
  "image_frequency": 0.4
}
```

### Style Customization

```json
{
  "preferred_tones": ["reflective", "opinion", "informative"],
  "topics_whitelist": ["AI", "technology", "startups"],
  "topics_blacklist": ["politics", "religion"],
  "visual_style": "tech_minimal"
}
```

See [User Configuration Guide](docs/user-config.md) for complete options.

## Usage Examples

### Training Your Style

```python
# Upload Twitter archive
await api.upload_twitter_archive("twitter-archive.zip")

# Or import via API
await api.import_tweets_from_api(max_tweets=3200)
```

### Generating Content

```python
# Manual generation
result = await content_generator.generate(
    user_id="user_123",
    topic="AI breakthroughs"
)

# Automatic (via scheduler)
# Content generated every 2-4 hours based on trends
```

### Monitoring Performance

```python
# Get analytics
analytics = await api.get_analytics(timeRange="30d")

print(f"Total tweets: {analytics.total_tweets}")
print(f"Avg engagement: {analytics.avg_engagement_rate}%")
print(f"Follower growth: +{analytics.follower_growth}")
```

## Deployment

### Quick Deploy to Fly.io

```bash
# Install Fly CLI
curl -L https://fly.io/install.sh | sh

# Login
fly auth login

# Deploy
fly launch
fly deploy
```

### Docker Compose (Self-hosted)

```bash
docker-compose -f docker-compose.prod.yml up -d
```

See [Deployment Guide](docs/deployment.md) for detailed instructions.

## Cost Estimation

### Monthly Operating Costs (Single User)

| Service | Cost |
|---------|------|
| OpenAI API (GPT-4) | $10-30 |
| Image Generation | $5-15 |
| Cloud Hosting | $20-50 |
| Database | $5-15 |
| Twitter API | $0-100 |
| **Total** | **$40-210/month** |

### Scaling (100 Users)

| Service | Cost |
|---------|------|
| OpenAI API | $500-1500 |
| Image Generation | $200-500 |
| Cloud Hosting | $200-500 |
| Database | $50-150 |
| **Total** | **$950-2650/month** |

## Security

- 🔒 All credentials encrypted at rest (AES-256)
- 🔒 TLS 1.3 for all connections
- 🔒 Rate limiting on all endpoints
- 🔒 Input validation and sanitization
- 🔒 SQL injection prevention
- 🔒 CSRF protection
- 🔒 Regular security audits

See [Security & Limits](docs/security-and-limits.md) for details.

## Roadmap

### Phase 1: MVP (Months 1-3) ✅
- Core content generation
- Style learning
- Basic dashboard
- Twitter integration

### Phase 2: Enhanced Content (Months 4-6) 🚧
- Image generation
- Trend monitoring
- Reply automation
- Multi-agent system

### Phase 3: Intelligence (Months 7-9) 📋
- Continuous learning
- Engagement optimization
- Advanced analytics
- Personality customization

### Phase 4: Scale (Months 10-12) 📋
- Multi-account management
- Enterprise features
- API for third-party apps
- White-label options

### Phase 5: Multi-Platform (Year 2) 📋
- LinkedIn integration
- Threads support
- Bluesky support
- Cross-platform posting

See [Roadmap](docs/roadmap.md) for complete development plan.

## Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Development Setup

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
pytest

# Run linter
ruff check .

# Format code
black .
```

## License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## Support

- **Documentation**: [docs/](docs/)
- **Issues**: [GitHub Issues](https://github.com/yourusername/xtwin-agent/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/xtwin-agent/discussions)
- **Email**: support@xtwin.app

## Acknowledgments

- OpenAI for GPT-4 API
- Anthropic for Claude API
- LangChain team for agent frameworks
- Twitter for API access
- Open source community

## Disclaimer

XTwin Agent is a productivity tool designed to amplify human creativity, not replace it. Users are responsible for:
- Content generated by their agents
- Compliance with Twitter's Terms of Service
- Appropriate disclosure of AI assistance
- Ethical use of automation

Always review and approve content before posting, especially during initial setup.

---

**Built with ❤️ by developers who believe AI should enhance human creativity, not replace it.**

**Star ⭐ this repo if you find it useful!**
