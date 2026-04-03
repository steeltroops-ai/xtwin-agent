---
inclusion: auto
---

# Coding Standards & Best Practices

## Core Principles

### INTJ Development Approach
1. Research before implementation
2. Plan architecture thoroughly
3. Proofread all code and documentation
4. Use latest stable versions (2026 standards)
5. Maintain decoupled, modular design
6. No premature optimization
7. Test-driven when appropriate

### Code Quality Standards
- Write clear, self-documenting code
- Avoid unnecessary abstractions
- Prefer composition over inheritance
- Keep functions small and focused
- Single responsibility principle
- DRY (Don't Repeat Yourself)
- SOLID principles

## Python Standards

### CRITICAL: Always Use Official Tools

**RULE**: Use official Python tools and standard practices. Never manually create virtual environments without proper commands.

### Project Initialization

**Python Virtual Environment** (Official Method):
```bash
# Create virtual environment (Python 3.11+)
python -m venv venv

# Activate (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Activate (Windows CMD)
venv\Scripts\activate.bat

# Activate (Linux/Mac)
source venv/bin/activate

# Verify activation
python --version
which python  # Should point to venv

# Install dependencies
pip install -r requirements.txt

# Install dev dependencies
pip install -r requirements-dev.txt
```

**FastAPI Project Structure** (After venv):
```bash
# Create necessary directories
New-Item -ItemType Directory -Force -Path backend/app/core
New-Item -ItemType Directory -Force -Path backend/app/models
New-Item -ItemType Directory -Force -Path backend/app/schemas
New-Item -ItemType Directory -Force -Path backend/app/features
New-Item -ItemType Directory -Force -Path backend/app/tasks
New-Item -ItemType Directory -Force -Path backend/app/utils
New-Item -ItemType Directory -Force -Path backend/tests/unit
New-Item -ItemType Directory -Force -Path backend/tests/integration
New-Item -ItemType Directory -Force -Path backend/tests/e2e
New-Item -ItemType Directory -Force -Path backend/alembic/versions
```

**Alembic Initialization** (Official Command):
```bash
# Initialize Alembic for database migrations
cd backend
alembic init alembic

# This creates:
# - alembic/ directory
# - alembic.ini configuration
# - alembic/env.py
# - alembic/script.py.mako
```

### Environment Management
```bash
# ALWAYS use virtual environments - NEVER install globally
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Code Style
```python
# Use Python 3.11+ features
from typing import TypedDict, NotRequired
from datetime import datetime, UTC

# Type hints are mandatory
def process_tweet(user_id: str, content: str) -> dict[str, any]:
    """Process tweet content.
    
    Args:
        user_id: User identifier
        content: Tweet text content
        
    Returns:
        Processed tweet data
    """
    return {"user_id": user_id, "content": content}

# Use dataclasses for data structures
from dataclasses import dataclass

@dataclass
class TweetConfig:
    max_length: int = 280
    include_media: bool = True
    tone: str = "professional"
```

### Linting & Formatting
```bash
# Use Ruff (fastest Python linter as of 2026)
pip install ruff

# Format code
ruff format .

# Lint code
ruff check .

# Type checking
pip install mypy
mypy app/
```

### Project Structure (Backend)
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration management
│   ├── dependencies.py         # Dependency injection
│   │
│   ├── core/                   # Core utilities (decoupled)
│   │   ├── __init__.py
│   │   ├── security.py         # Auth, encryption
│   │   ├── database.py         # DB connection
│   │   └── cache.py            # Redis operations
│   │
│   ├── models/                 # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── tweet.py
│   │   └── config.py
│   │
│   ├── schemas/                # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── tweet.py
│   │   └── config.py
│   │
│   ├── features/               # Feature modules (DECOUPLED)
│   │   ├── auth/               # Authentication feature
│   │   │   ├── __init__.py
│   │   │   ├── router.py
│   │   │   ├── service.py
│   │   │   ├── dependencies.py
│   │   │   └── schemas.py
│   │   │
│   │   ├── content_generation/ # Content generation feature
│   │   │   ├── __init__.py
│   │   │   ├── router.py
│   │   │   ├── service.py
│   │   │   ├── agents/
│   │   │   │   ├── research.py
│   │   │   │   ├── writing.py
│   │   │   │   └── editor.py
│   │   │   └── schemas.py
│   │   │
│   │   ├── style_learning/     # Style learning feature
│   │   │   ├── __init__.py
│   │   │   ├── router.py
│   │   │   ├── service.py
│   │   │   ├── embeddings.py
│   │   │   └── schemas.py
│   │   │
│   │   ├── trend_monitoring/   # Trend monitoring feature
│   │   │   ├── __init__.py
│   │   │   ├── router.py
│   │   │   ├── service.py
│   │   │   ├── sources/
│   │   │   │   ├── twitter.py
│   │   │   │   ├── reddit.py
│   │   │   │   └── hackernews.py
│   │   │   └── schemas.py
│   │   │
│   │   ├── image_generation/   # Image generation feature
│   │   │   ├── __init__.py
│   │   │   ├── router.py
│   │   │   ├── service.py
│   │   │   ├── providers/
│   │   │   │   ├── dalle.py
│   │   │   │   └── stable_diffusion.py
│   │   │   └── schemas.py
│   │   │
│   │   └── analytics/          # Analytics feature
│   │       ├── __init__.py
│   │       ├── router.py
│   │       ├── service.py
│   │       └── schemas.py
│   │
│   ├── tasks/                  # Celery tasks (decoupled)
│   │   ├── __init__.py
│   │   ├── content.py
│   │   ├── posting.py
│   │   └── analytics.py
│   │
│   └── utils/                  # Shared utilities
│       ├── __init__.py
│       ├── logging.py
│       └── validators.py
│
├── tests/                      # Test structure mirrors app/
│   ├── unit/
│   ├── integration/
│   └── e2e/
│
├── alembic/                    # Database migrations
├── requirements.txt
├── requirements-dev.txt
└── pyproject.toml
```

### Feature Module Pattern (Decoupled)
```python
# features/content_generation/service.py
class ContentGenerationService:
    """Isolated service - no direct imports from other features"""
    
    def __init__(self, db_session, cache_client):
        self.db = db_session
        self.cache = cache_client
    
    async def generate_content(self, user_id: str) -> dict:
        # Feature logic isolated here
        pass

# features/content_generation/router.py
from fastapi import APIRouter, Depends
from .service import ContentGenerationService
from .schemas import ContentRequest, ContentResponse

router = APIRouter(prefix="/content", tags=["content"])

@router.post("/generate", response_model=ContentResponse)
async def generate_content(
    request: ContentRequest,
    service: ContentGenerationService = Depends()
):
    return await service.generate_content(request.user_id)
```

## Frontend Standards (Next.js + Bun)

### CRITICAL: Always Use Official Commands

**RULE**: Always use official CLI commands for project initialization. Never manually create project structure.

### Project Initialization

**Next.js with Bun** (Official Command):
```bash
# Initialize new Next.js project with Bun
bun create next-app@latest frontend --typescript --tailwind --app --src-dir --import-alias "@/*" --no-git

# This creates:
# - Next.js 16+ (latest)
# - TypeScript configured
# - Tailwind CSS 4+ configured
# - App Router
# - src/ directory
# - @ import alias
```

**After initialization, add custom folders**:
```bash
# Add feature-based folders
New-Item -ItemType Directory -Force -Path frontend/src/features
New-Item -ItemType Directory -Force -Path frontend/src/components/ui
New-Item -ItemType Directory -Force -Path frontend/src/components/layout
New-Item -ItemType Directory -Force -Path frontend/tests/unit
New-Item -ItemType Directory -Force -Path frontend/tests/integration
New-Item -ItemType Directory -Force -Path frontend/tests/e2e
```

### Package Manager
```bash
# ALWAYS use Bun (fastest package manager as of 2026)
curl -fsSL https://bun.sh/install | bash

# Install dependencies
bun install

# Add new package
bun add package-name

# Add dev dependency
bun add -d package-name

# Run dev server
bun run dev

# Build
bun run build
```

### Framework Choice: Next.js 16+
Next.js is preferred over Vite+React for:
- Built-in SSR/SSG capabilities
- API routes (backend-for-frontend pattern)
- Image optimization
- Better SEO
- File-based routing
- Server components (React 19+)

### Project Structure (Frontend)
```
frontend/
├── src/
│   ├── app/                    # Next.js 15 app directory
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   ├── (auth)/             # Route groups
│   │   │   ├── login/
│   │   │   └── signup/
│   │   └── (dashboard)/
│   │       ├── layout.tsx
│   │       ├── page.tsx
│   │       ├── config/
│   │       ├── analytics/
│   │       └── queue/
│   │
│   ├── features/               # Feature modules (DECOUPLED)
│   │   ├── auth/
│   │   │   ├── components/
│   │   │   ├── hooks/
│   │   │   ├── api/
│   │   │   └── types.ts
│   │   │
│   │   ├── content/
│   │   │   ├── components/
│   │   │   ├── hooks/
│   │   │   ├── api/
│   │   │   └── types.ts
│   │   │
│   │   ├── analytics/
│   │   │   ├── components/
│   │   │   ├── hooks/
│   │   │   ├── api/
│   │   │   └── types.ts
│   │   │
│   │   └── style-training/
│   │       ├── components/
│   │       ├── hooks/
│   │       ├── api/
│   │       └── types.ts
│   │
│   ├── components/             # Shared components only
│   │   ├── ui/                 # shadcn/ui components
│   │   └── layout/
│   │
│   ├── lib/                    # Shared utilities
│   │   ├── api-client.ts
│   │   ├── utils.ts
│   │   └── constants.ts
│   │
│   └── types/                  # Shared types only
│       └── global.ts
│
├── public/
├── package.json
├── tsconfig.json
├── next.config.js
└── tailwind.config.ts
```

### TypeScript Standards
```typescript
// Use strict mode
// tsconfig.json
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true
  }
}

// Explicit types, no 'any'
interface TweetData {
  id: string
  content: string
  createdAt: Date
  metrics: {
    likes: number
    retweets: number
  }
}

// Use const assertions
const TWEET_TONES = ['reflective', 'opinion', 'informative'] as const
type TweetTone = typeof TWEET_TONES[number]

// Feature module example (decoupled)
// features/content/api/content-api.ts
export class ContentAPI {
  private baseUrl: string
  
  constructor(baseUrl: string) {
    this.baseUrl = baseUrl
  }
  
  async generateContent(userId: string): Promise<ContentResponse> {
    // API logic isolated to this feature
  }
}
```

### Component Standards
```typescript
// Use Server Components by default (Next.js 15)
// app/dashboard/page.tsx
import { ContentList } from '@/features/content/components/ContentList'

export default async function DashboardPage() {
  const data = await fetchData() // Server-side
  return <ContentList data={data} />
}

// Client Components only when needed
// features/content/components/ContentForm.tsx
'use client'

import { useState } from 'react'

export function ContentForm() {
  const [content, setContent] = useState('')
  // Interactive logic here
}

// No prop drilling - use composition
function Dashboard() {
  return (
    <DashboardLayout>
      <ContentSection />
      <AnalyticsSection />
    </DashboardLayout>
  )
}
```

## Decoupling Guidelines

### Feature Independence
```
Each feature module must:
1. Have its own types/interfaces
2. Have its own API client
3. Not import from other features
4. Communicate via events or shared services
5. Be removable without breaking other features
```

### Shared Code Policy
```
Only place in shared locations:
- UI components (truly reusable)
- Utility functions (pure functions)
- Type definitions (used by 3+ features)
- API client base class
- Constants (app-wide)

Everything else stays in feature modules.
```

### Event-Driven Communication
```typescript
// Use event bus for inter-feature communication
// lib/event-bus.ts
class EventBus {
  private listeners = new Map<string, Set<Function>>()
  
  emit(event: string, data: any) {
    this.listeners.get(event)?.forEach(fn => fn(data))
  }
  
  on(event: string, callback: Function) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, new Set())
    }
    this.listeners.get(event)!.add(callback)
  }
}

// features/content/service.ts
eventBus.emit('content:generated', { tweetId: '123' })

// features/analytics/service.ts
eventBus.on('content:generated', (data) => {
  // Track generation event
})
```

## Documentation Standards

### Code Comments
```python
# Use docstrings for all public functions/classes
def calculate_engagement_rate(likes: int, impressions: int) -> float:
    """Calculate engagement rate percentage.
    
    Args:
        likes: Number of likes received
        impressions: Number of times content was viewed
        
    Returns:
        Engagement rate as percentage (0-100)
        
    Raises:
        ValueError: If impressions is zero
    """
    if impressions == 0:
        raise ValueError("Impressions cannot be zero")
    return (likes / impressions) * 100

# Inline comments only for complex logic
# Calculate weighted score: recency (40%) + relevance (60%)
score = (recency_score * 0.4) + (relevance_score * 0.6)
```

### Mermaid Diagrams
```markdown
# Use Mermaid for architecture documentation

## Content Generation Flow
```mermaid
graph TD
    A[User Request] --> B[Research Agent]
    B --> C[Writing Agent]
    C --> D[Editor Agent]
    D --> E{Quality Check}
    E -->|Pass| F[Queue Tweet]
    E -->|Fail| C
    F --> G[Schedule Posting]
```

## Testing Standards

See [Testing Strategy](.kiro/steering/testing-strategy.md) for comprehensive testing guidelines.

## Version Control

### Commit Messages
```
feat(content): add multi-tone generation support
fix(auth): resolve token refresh race condition
docs(api): update authentication endpoints
refactor(style): extract embedding logic to service
test(trends): add Reddit API integration tests
perf(db): optimize vector similarity queries
```

### Branch Strategy
```
main          - Production-ready code
develop       - Integration branch
feature/*     - New features
fix/*         - Bug fixes
refactor/*    - Code improvements
docs/*        - Documentation updates
```

## Performance Standards

### Backend
- API response time: <200ms (p95)
- Database queries: <50ms (p95)
- Background tasks: Non-blocking
- Memory usage: <512MB per worker

### Frontend
- First Contentful Paint: <1.5s
- Time to Interactive: <3s
- Bundle size: <200KB (initial)
- Lighthouse score: >90

## Security Standards

See [Security & Limits](../docs/security-and-limits.md) for comprehensive security guidelines.

### Key Requirements
- All secrets in environment variables
- Input validation on all endpoints
- SQL injection prevention (parameterized queries)
- XSS prevention (output encoding)
- CSRF tokens for state-changing operations
- Rate limiting on all public endpoints

## References

Related documentation:
- [Architecture](../docs/architecture.md) - System architecture
- [Tech Stack](../docs/tech-stack.md) - Technology decisions
- [Implementation Guide](../docs/implementation-guide.md) - Build instructions
- [Testing Strategy](.kiro/steering/testing-strategy.md) - Testing approach
- [Development Workflow](.kiro/steering/development-workflow.md) - Development process
