---
inclusion: auto
---

# Development Workflow

## INTJ Development Process

### Phase 1: Research & Planning
Before writing any code:
1. Understand the problem completely
2. Research existing solutions
3. Design architecture on paper/diagrams
4. Identify potential issues
5. Plan implementation steps
6. Review with team (if applicable)

### Phase 2: Implementation
1. Create feature branch
2. Write failing tests first (TDD when appropriate)
3. Implement minimal solution
4. Refactor for clarity
5. Add documentation
6. Self-review code

### Phase 3: Validation
1. Run all tests
2. Check code coverage
3. Run linters and formatters
4. Test manually in development
5. Create pull request
6. Address review feedback

## Git Workflow

### Branch Strategy
```mermaid
gitGraph
    commit id: "Initial"
    branch develop
    checkout develop
    commit id: "Setup"
    branch feature/content-gen
    checkout feature/content-gen
    commit id: "Add research agent"
    commit id: "Add writing agent"
    checkout develop
    merge feature/content-gen
    checkout main
    merge develop tag: "v1.0.0"
```

### Branch Naming
```
feature/short-description    # New features
fix/issue-description        # Bug fixes
refactor/component-name      # Code improvements
docs/section-name           # Documentation
test/feature-name           # Test additions
perf/optimization-area      # Performance improvements
```

### Commit Convention
```bash
# Format: <type>(<scope>): <subject>

# Types:
feat     # New feature
fix      # Bug fix
docs     # Documentation only
style    # Code style (formatting, no logic change)
refactor # Code restructuring
perf     # Performance improvement
test     # Adding tests
chore    # Maintenance tasks

# Examples:
git commit -m "feat(content): implement multi-agent generation system"
git commit -m "fix(auth): resolve token expiration race condition"
git commit -m "docs(api): add authentication endpoint examples"
git commit -m "refactor(style): extract embedding logic to service layer"
git commit -m "test(trends): add Reddit API integration tests"
git commit -m "perf(db): optimize vector similarity search queries"
```

## Feature Development Workflow

### 1. Create Feature Branch
```bash
# Update develop branch
git checkout develop
git pull origin develop

# Create feature branch
git checkout -b feature/content-generation

# Push to remote
git push -u origin feature/content-generation
```

### 2. Implement Feature (Decoupled)
```bash
# Backend feature structure
mkdir -p backend/app/features/content_generation/{agents,schemas}
touch backend/app/features/content_generation/__init__.py
touch backend/app/features/content_generation/router.py
touch backend/app/features/content_generation/service.py
touch backend/app/features/content_generation/schemas.py

# Frontend feature structure
mkdir -p frontend/src/features/content/{components,hooks,api}
touch frontend/src/features/content/types.ts
```

### 3. Write Tests First
```python
# tests/unit/test_content_service.py
import pytest
from app.features.content_generation.service import ContentService

@pytest.mark.asyncio
async def test_generate_content():
    service = ContentService()
    result = await service.generate("user123", "AI trends")
    assert result is not None
    assert len(result.content) <= 280
```

### 4. Implement Feature
```python
# app/features/content_generation/service.py
class ContentService:
    async def generate(self, user_id: str, topic: str) -> ContentResult:
        # Implementation
        pass
```

### 5. Run Tests & Linters
```bash
# Backend
cd backend
source venv/bin/activate
pytest
ruff check .
ruff format .
mypy app/

# Frontend
cd frontend
bun test
bun run lint
bun run format
```

### 6. Commit Changes
```bash
git add .
git commit -m "feat(content): implement content generation service"
git push origin feature/content-generation
```

### 7. Create Pull Request
```markdown
## Description
Implements multi-agent content generation system with research, writing, and editor agents.

## Changes
- Added ContentGenerationService with agent orchestration
- Implemented research agent for trend discovery
- Implemented writing agent with RAG
- Implemented editor agent for quality control
- Added comprehensive tests (95% coverage)

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed
- [ ] Performance tested

## Documentation
- [ ] Code documented
- [ ] API docs updated
- [ ] User docs updated (if needed)

## Related Issues
Closes #123

## Screenshots (if applicable)
[Add screenshots]
```

## Code Review Process

### Reviewer Checklist
- [ ] Code follows standards (see [Coding Standards](.kiro/steering/coding-standards.md))
- [ ] Tests are comprehensive
- [ ] Documentation is clear
- [ ] No security vulnerabilities
- [ ] Performance is acceptable
- [ ] Feature is decoupled properly
- [ ] Error handling is robust
- [ ] Logging is appropriate

### Review Response
```bash
# Address feedback
git checkout feature/content-generation
# Make changes
git add .
git commit -m "refactor(content): address review feedback"
git push origin feature/content-generation
```

## Merge Process

### Before Merging
```bash
# Update with latest develop
git checkout develop
git pull origin develop
git checkout feature/content-generation
git rebase develop

# Resolve conflicts if any
# Run tests again
pytest
bun test

# Push
git push origin feature/content-generation --force-with-lease
```

### Merge to Develop
```bash
# Squash merge for clean history
git checkout develop
git merge --squash feature/content-generation
git commit -m "feat(content): add multi-agent content generation system"
git push origin develop

# Delete feature branch
git branch -d feature/content-generation
git push origin --delete feature/content-generation
```

## Release Process

### Version Numbering
```
MAJOR.MINOR.PATCH

MAJOR: Breaking changes
MINOR: New features (backward compatible)
PATCH: Bug fixes

Examples:
1.0.0 - Initial release
1.1.0 - Added image generation
1.1.1 - Fixed authentication bug
2.0.0 - Redesigned API (breaking)
```

### Release Workflow
```bash
# Create release branch
git checkout develop
git checkout -b release/1.1.0

# Update version numbers
# backend/app/__init__.py
__version__ = "1.1.0"

# frontend/package.json
"version": "1.1.0"

# Update CHANGELOG.md
# Run final tests
pytest
bun test

# Merge to main
git checkout main
git merge release/1.1.0
git tag -a v1.1.0 -m "Release version 1.1.0"
git push origin main --tags

# Merge back to develop
git checkout develop
git merge release/1.1.0
git push origin develop

# Delete release branch
git branch -d release/1.1.0
```

## Hotfix Process

### Critical Bug Fix
```bash
# Create hotfix branch from main
git checkout main
git checkout -b hotfix/auth-token-expiry

# Fix the bug
# Add tests
# Update version (patch)

# Merge to main
git checkout main
git merge hotfix/auth-token-expiry
git tag -a v1.1.2 -m "Hotfix: auth token expiry"
git push origin main --tags

# Merge to develop
git checkout develop
git merge hotfix/auth-token-expiry
git push origin develop

# Delete hotfix branch
git branch -d hotfix/auth-token-expiry
```

## Development Environment Setup

### Initial Setup
```bash
# Clone repository
git clone https://github.com/yourusername/xtwin-agent.git
cd xtwin-agent

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt

# Frontend setup
cd ../frontend
bun install

# Start services
docker-compose up -d postgres redis

# Run migrations
cd ../backend
alembic upgrade head

# Create .env files
cp .env.example .env
# Edit .env with your credentials
```

### Daily Development
```bash
# Start backend
cd backend
source venv/bin/activate
uvicorn app.main:app --reload

# Start frontend (new terminal)
cd frontend
bun run dev

# Start workers (new terminal)
cd backend
source venv/bin/activate
celery -A app.tasks worker --loglevel=info

# Start scheduler (new terminal)
cd backend
source venv/bin/activate
celery -A app.tasks beat --loglevel=info
```

## Debugging Workflow

### Backend Debugging
```python
# Use debugpy for VS Code
import debugpy
debugpy.listen(5678)
debugpy.wait_for_client()

# Or use pdb
import pdb; pdb.set_trace()

# Logging
import structlog
logger = structlog.get_logger()
logger.info("debug_point", user_id=user_id, data=data)
```

### Frontend Debugging
```typescript
// Use React DevTools
// Use browser debugger
debugger;

// Console logging (remove before commit)
console.log('Debug:', data)

// Use React Query DevTools
import { ReactQueryDevtools } from '@tanstack/react-query-devtools'
```

## Database Migrations

### Create Migration
```bash
cd backend
source venv/bin/activate

# Auto-generate migration
alembic revision --autogenerate -m "add_user_preferences_table"

# Manual migration
alembic revision -m "add_custom_index"

# Edit migration file in alembic/versions/
# Review changes carefully

# Apply migration
alembic upgrade head

# Rollback if needed
alembic downgrade -1
```

### Migration Best Practices
1. Always review auto-generated migrations
2. Test migrations on development database first
3. Make migrations reversible (implement downgrade)
4. Keep migrations small and focused
5. Never edit applied migrations
6. Backup database before production migrations

## Dependency Management

### Backend Dependencies
```bash
# Add new dependency
pip install package-name
pip freeze > requirements.txt

# Or use pip-tools
pip-compile requirements.in
pip-sync requirements.txt

# Update dependencies
pip install --upgrade package-name
pip freeze > requirements.txt
```

### Frontend Dependencies
```bash
# Add dependency
bun add package-name

# Add dev dependency
bun add -d package-name

# Update dependencies
bun update

# Check for outdated packages
bun outdated
```

## Performance Profiling

### Backend Profiling
```python
# Use cProfile
python -m cProfile -o profile.stats app/main.py

# Analyze with snakeviz
pip install snakeviz
snakeviz profile.stats

# Or use py-spy for production
py-spy record -o profile.svg -- python app/main.py
```

### Frontend Profiling
```typescript
// Use React Profiler
import { Profiler } from 'react'

<Profiler id="ContentGeneration" onRender={onRenderCallback}>
  <ContentGeneration />
</Profiler>

// Use Chrome DevTools Performance tab
// Use Lighthouse for overall performance
```

## Documentation Updates

### When to Update Docs
- New features added
- API changes
- Configuration changes
- Architecture changes
- Breaking changes

### Documentation Locations
```
docs/                           # User-facing documentation
├── system-overview.md
├── architecture.md
├── tech-stack.md
└── ...

.kiro/steering/                 # Development guidelines
├── coding-standards.md
├── testing-strategy.md
└── development-workflow.md

README.md                       # Project overview
CHANGELOG.md                    # Version history
CONTRIBUTING.md                 # Contribution guidelines
```

## Troubleshooting Common Issues

### Backend Issues
```bash
# Database connection errors
docker-compose restart postgres
alembic upgrade head

# Redis connection errors
docker-compose restart redis

# Import errors
pip install -r requirements.txt

# Migration conflicts
alembic downgrade -1
alembic upgrade head
```

### Frontend Issues
```bash
# Build errors
rm -rf node_modules
bun install

# Type errors
bun run type-check

# Cache issues
rm -rf .next
bun run build
```

## References

Related documentation:
- [Coding Standards](.kiro/steering/coding-standards.md) - Code quality guidelines
- [Testing Strategy](.kiro/steering/testing-strategy.md) - Testing approach
- [Architecture](../docs/architecture.md) - System architecture
- [Implementation Guide](../docs/implementation-guide.md) - Build instructions
- [Deployment](../docs/deployment.md) - Production deployment
