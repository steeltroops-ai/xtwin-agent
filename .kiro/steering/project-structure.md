---
inclusion: auto
---

# Project Structure

## Repository Organization

```
xtwin-agent/
├── .github/
│   └── workflows/
│       ├── test.yml
│       ├── deploy.yml
│       └── security-scan.yml
│
├── .kiro/
│   └── steering/
│       ├── coding-standards.md
│       ├── testing-strategy.md
│       ├── development-workflow.md
│       ├── architecture-decisions.md
│       ├── project-structure.md
│       └── security-guidelines.md
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── dependencies.py
│   │   │
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── security.py
│   │   │   ├── database.py
│   │   │   ├── cache.py
│   │   │   └── logging.py
│   │   │
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── user.py
│   │   │   ├── tweet.py
│   │   │   ├── config.py
│   │   │   └── analytics.py
│   │   │
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── tweet.py
│   │   │   ├── config.py
│   │   │   └── analytics.py
│   │   │
│   │   ├── features/
│   │   │   ├── __init__.py
│   │   │   │
│   │   │   ├── auth/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── router.py
│   │   │   │   ├── service.py
│   │   │   │   ├── dependencies.py
│   │   │   │   ├── schemas.py
│   │   │   │   └── utils.py
│   │   │   │
│   │   │   ├── content_generation/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── router.py
│   │   │   │   ├── service.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── agents/
│   │   │   │   │   ├── __init__.py
│   │   │   │   │   ├── research.py
│   │   │   │   │   ├── writing.py
│   │   │   │   │   ├── editor.py
│   │   │   │   │   └── orchestrator.py
│   │   │   │   └── prompts/
│   │   │   │       ├── research.txt
│   │   │   │       ├── writing.txt
│   │   │   │       └── editor.txt
│   │   │   │
│   │   │   ├── style_learning/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── router.py
│   │   │   │   ├── service.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── embeddings.py
│   │   │   │   ├── analyzer.py
│   │   │   │   └── profile_builder.py
│   │   │   │
│   │   │   ├── trend_monitoring/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── router.py
│   │   │   │   ├── service.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── sources/
│   │   │   │   │   ├── __init__.py
│   │   │   │   │   ├── base.py
│   │   │   │   │   ├── twitter.py
│   │   │   │   │   ├── reddit.py
│   │   │   │   │   ├── hackernews.py
│   │   │   │   │   └── news_api.py
│   │   │   │   ├── clustering.py
│   │   │   │   └── scoring.py
│   │   │   │
│   │   │   ├── image_generation/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── router.py
│   │   │   │   ├── service.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── providers/
│   │   │   │   │   ├── __init__.py
│   │   │   │   │   ├── base.py
│   │   │   │   │   ├── dalle.py
│   │   │   │   │   ├── stable_diffusion.py
│   │   │   │   │   └── stock_photos.py
│   │   │   │   └── prompt_builder.py
│   │   │   │
│   │   │   ├── posting/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── router.py
│   │   │   │   ├── service.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── scheduler.py
│   │   │   │   └── twitter_client.py
│   │   │   │
│   │   │   ├── analytics/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── router.py
│   │   │   │   ├── service.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── metrics.py
│   │   │   │   └── reports.py
│   │   │   │
│   │   │   └── user_config/
│   │   │       ├── __init__.py
│   │   │       ├── router.py
│   │   │       ├── service.py
│   │   │       └── schemas.py
│   │   │
│   │   ├── tasks/
│   │   │   ├── __init__.py
│   │   │   ├── celery_app.py
│   │   │   ├── content.py
│   │   │   ├── posting.py
│   │   │   ├── trends.py
│   │   │   └── analytics.py
│   │   │
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── logging.py
│   │       ├── validators.py
│   │       ├── formatters.py
│   │       └── exceptions.py
│   │
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   │
│   │   ├── unit/
│   │   │   ├── test_services/
│   │   │   ├── test_agents/
│   │   │   └── test_utils/
│   │   │
│   │   ├── integration/
│   │   │   ├── test_content_generation.py
│   │   │   ├── test_style_learning.py
│   │   │   └── test_api_endpoints.py
│   │   │
│   │   ├── e2e/
│   │   │   ├── test_user_workflow.py
│   │   │   └── test_posting_workflow.py
│   │   │
│   │   └── fixtures/
│   │       ├── users.py
│   │       ├── tweets.py
│   │       └── configs.py
│   │
│   ├── alembic/
│   │   ├── versions/
│   │   ├── env.py
│   │   └── script.py.mako
│   │
│   ├── scripts/
│   │   ├── init_db.py
│   │   ├── seed_data.py
│   │   └── migrate_data.py
│   │
│   ├── .env.example
│   ├── .gitignore
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── pyproject.toml
│   ├── pytest.ini
│   └── README.md
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx
│   │   │   ├── page.tsx
│   │   │   ├── globals.css
│   │   │   │
│   │   │   ├── (auth)/
│   │   │   │   ├── login/
│   │   │   │   │   └── page.tsx
│   │   │   │   └── signup/
│   │   │   │       └── page.tsx
│   │   │   │
│   │   │   ├── (dashboard)/
│   │   │   │   ├── layout.tsx
│   │   │   │   ├── page.tsx
│   │   │   │   ├── config/
│   │   │   │   │   └── page.tsx
│   │   │   │   ├── style/
│   │   │   │   │   └── page.tsx
│   │   │   │   ├── queue/
│   │   │   │   │   └── page.tsx
│   │   │   │   └── analytics/
│   │   │   │       └── page.tsx
│   │   │   │
│   │   │   └── api/
│   │   │       └── [...route]/
│   │   │           └── route.ts
│   │   │
│   │   ├── features/
│   │   │   ├── auth/
│   │   │   │   ├── components/
│   │   │   │   │   ├── LoginForm.tsx
│   │   │   │   │   └── SignupForm.tsx
│   │   │   │   ├── hooks/
│   │   │   │   │   └── useAuth.ts
│   │   │   │   ├── api/
│   │   │   │   │   └── auth-api.ts
│   │   │   │   └── types.ts
│   │   │   │
│   │   │   ├── content/
│   │   │   │   ├── components/
│   │   │   │   │   ├── ContentList.tsx
│   │   │   │   │   ├── ContentCard.tsx
│   │   │   │   │   └── ContentForm.tsx
│   │   │   │   ├── hooks/
│   │   │   │   │   ├── useContent.ts
│   │   │   │   │   └── useContentQueue.ts
│   │   │   │   ├── api/
│   │   │   │   │   └── content-api.ts
│   │   │   │   └── types.ts
│   │   │   │
│   │   │   ├── analytics/
│   │   │   │   ├── components/
│   │   │   │   │   ├── EngagementChart.tsx
│   │   │   │   │   ├── MetricsCard.tsx
│   │   │   │   │   └── TrendChart.tsx
│   │   │   │   ├── hooks/
│   │   │   │   │   └── useAnalytics.ts
│   │   │   │   ├── api/
│   │   │   │   │   └── analytics-api.ts
│   │   │   │   └── types.ts
│   │   │   │
│   │   │   └── style-training/
│   │   │       ├── components/
│   │   │       │   ├── UploadForm.tsx
│   │   │       │   └── StyleProfile.tsx
│   │   │       ├── hooks/
│   │   │       │   └── useStyleTraining.ts
│   │   │       ├── api/
│   │   │       │   └── style-api.ts
│   │   │       └── types.ts
│   │   │
│   │   ├── components/
│   │   │   ├── ui/
│   │   │   │   ├── button.tsx
│   │   │   │   ├── card.tsx
│   │   │   │   ├── input.tsx
│   │   │   │   └── ...
│   │   │   └── layout/
│   │   │       ├── Header.tsx
│   │   │       ├── Sidebar.tsx
│   │   │       └── Footer.tsx
│   │   │
│   │   ├── lib/
│   │   │   ├── api-client.ts
│   │   │   ├── utils.ts
│   │   │   ├── constants.ts
│   │   │   └── event-bus.ts
│   │   │
│   │   └── types/
│   │       └── global.ts
│   │
│   ├── public/
│   │   ├── images/
│   │   └── fonts/
│   │
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   └── e2e/
│   │
│   ├── .env.example
│   ├── .gitignore
│   ├── bun.lockb
│   ├── components.json
│   ├── next.config.js
│   ├── package.json
│   ├── postcss.config.js
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   └── README.md
│
├── docs/
│   ├── system-overview.md
│   ├── architecture.md
│   ├── tech-stack.md
│   ├── agent-design.md
│   ├── content-engine.md
│   ├── image-engine.md
│   ├── trend-engine.md
│   ├── memory-system.md
│   ├── user-config.md
│   ├── deployment.md
│   ├── security-and-limits.md
│   ├── frontend-dashboard.md
│   ├── implementation-guide.md
│   └── roadmap.md
│
├── infrastructure/
│   ├── docker/
│   │   ├── Dockerfile.backend
│   │   ├── Dockerfile.frontend
│   │   └── Dockerfile.worker
│   │
│   ├── kubernetes/
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   └── ingress.yaml
│   │
│   └── terraform/
│       ├── main.tf
│       ├── variables.tf
│       └── outputs.tf
│
├── scripts/
│   ├── setup.sh
│   ├── deploy.sh
│   └── backup.sh
│
├── .gitignore
├── .dockerignore
├── docker-compose.yml
├── docker-compose.prod.yml
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

## Directory Purposes

### Backend Structure

#### `/app/core/`
Shared core utilities used across features:
- Database connection management
- Security utilities (encryption, hashing)
- Caching layer
- Logging configuration

#### `/app/models/`
SQLAlchemy ORM models representing database tables.
One file per major entity.

#### `/app/schemas/`
Pydantic schemas for request/response validation.
Mirrors models structure.

#### `/app/features/`
Feature modules following strict decoupling:
- Each feature is self-contained
- No cross-feature imports
- Communication via events or shared services
- Can be removed without breaking others

Feature module structure:
```
feature_name/
├── __init__.py
├── router.py        # FastAPI routes
├── service.py       # Business logic
├── schemas.py       # Feature-specific schemas
├── dependencies.py  # Feature dependencies
└── utils.py         # Feature utilities
```

#### `/app/tasks/`
Celery background tasks:
- Content generation tasks
- Posting scheduler tasks
- Analytics collection tasks
- Trend monitoring tasks

#### `/app/utils/`
Shared utilities (pure functions only):
- Validators
- Formatters
- Custom exceptions
- Helper functions

### Frontend Structure

#### `/src/app/`
Next.js 15 App Router:
- Route groups for organization
- Server components by default
- API routes for BFF pattern

#### `/src/features/`
Feature modules (decoupled):
- Each feature has components, hooks, API client
- No cross-feature imports
- Self-contained and removable

Feature module structure:
```
feature_name/
├── components/      # Feature-specific components
├── hooks/          # Feature-specific hooks
├── api/            # Feature API client
└── types.ts        # Feature types
```

#### `/src/components/`
Shared components only:
- UI primitives (shadcn/ui)
- Layout components
- Truly reusable components

#### `/src/lib/`
Shared utilities:
- API client base
- Utility functions
- Constants
- Event bus

### Documentation Structure

#### `/docs/`
User-facing documentation:
- System architecture
- Implementation guides
- Deployment instructions
- API documentation

#### `/.kiro/steering/`
Development guidelines:
- Coding standards
- Testing strategy
- Development workflow
- Architecture decisions
- Security guidelines

## File Naming Conventions

### Python Files
```
snake_case.py           # All Python files
test_feature_name.py    # Test files
__init__.py            # Package initialization
```

### TypeScript Files
```
PascalCase.tsx         # React components
camelCase.ts           # Utilities, hooks
kebab-case.test.tsx    # Test files
types.ts               # Type definitions
```

### Configuration Files
```
.env.example           # Environment template
docker-compose.yml     # Docker configuration
tsconfig.json         # TypeScript config
pyproject.toml        # Python project config
```

## Import Conventions

### Backend Imports
```python
# Standard library
import os
from datetime import datetime

# Third-party
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

# Local - absolute imports from app root
from app.core.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate

# Feature-local - relative imports within feature
from .service import ContentService
from .schemas import ContentRequest
```

### Frontend Imports
```typescript
// React
import { useState, useEffect } from 'react'

// Next.js
import Link from 'next/link'
import Image from 'next/image'

// Third-party
import { useQuery } from '@tanstack/react-query'

// Absolute imports with @ alias
import { Button } from '@/components/ui/button'
import { apiClient } from '@/lib/api-client'

// Feature-local - relative imports
import { useContent } from './hooks/useContent'
import { ContentCard } from './components/ContentCard'
```

## Configuration Files

### Backend Configuration
- `.env` - Environment variables (not committed)
- `.env.example` - Environment template
- `pyproject.toml` - Python project metadata
- `requirements.txt` - Production dependencies
- `requirements-dev.txt` - Development dependencies
- `pytest.ini` - Pytest configuration
- `alembic.ini` - Database migration config

### Frontend Configuration
- `.env.local` - Local environment (not committed)
- `.env.example` - Environment template
- `package.json` - Dependencies and scripts
- `tsconfig.json` - TypeScript configuration
- `next.config.js` - Next.js configuration
- `tailwind.config.ts` - Tailwind CSS config
- `components.json` - shadcn/ui config

## References

Related documentation:
- [Coding Standards](.kiro/steering/coding-standards.md) - Code organization rules
- [Architecture](../docs/architecture.md) - System architecture
- [Implementation Guide](../docs/implementation-guide.md) - Build instructions
- [Development Workflow](.kiro/steering/development-workflow.md) - Development process
