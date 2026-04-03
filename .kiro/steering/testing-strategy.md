---
inclusion: auto
---

# Testing Strategy

## Testing Philosophy

### INTJ Approach to Testing
1. Test critical paths first
2. Automate repetitive tests
3. Focus on integration over unit tests
4. Test behavior, not implementation
5. Maintain test independence
6. Keep tests fast and reliable

### Testing Pyramid
```mermaid
graph TD
    A[E2E Tests - 10%] --> B[Integration Tests - 30%]
    B --> C[Unit Tests - 60%]
    
    style A fill:#ff6b6b
    style B fill:#ffd93d
    style C fill:#6bcf7f
```

## Backend Testing (Python)

### Test Framework Stack
```bash
# Install testing dependencies
pip install pytest pytest-asyncio pytest-cov httpx faker

# requirements-dev.txt
pytest==8.0.1
pytest-asyncio==0.23.5
pytest-cov==4.1.0
httpx==0.26.0
faker==24.0.0
pytest-mock==3.12.0
```

### Test Structure
```
tests/
├── unit/                       # Fast, isolated tests
│   ├── test_services/
│   │   ├── test_content_service.py
│   │   ├── test_style_service.py
│   │   └── test_trend_service.py
│   ├── test_utils/
│   └── test_models/
│
├── integration/                # Feature integration tests
│   ├── test_content_generation.py
│   ├── test_style_learning.py
│   ├── test_trend_monitoring.py
│   └── test_api_endpoints.py
│
├── e2e/                        # End-to-end workflows
│   ├── test_user_onboarding.py
│   ├── test_content_workflow.py
│   └── test_posting_workflow.py
│
├── fixtures/                   # Shared test data
│   ├── users.py
│   ├── tweets.py
│   └── configs.py
│
└── conftest.py                 # Pytest configuration
```

### Unit Test Example
```python
# tests/unit/test_services/test_content_service.py
import pytest
from app.features.content_generation.service import ContentGenerationService

@pytest.fixture
def content_service(mock_db, mock_cache):
    """Create content service with mocked dependencies."""
    return ContentGenerationService(db=mock_db, cache=mock_cache)

@pytest.mark.asyncio
async def test_generate_content_success(content_service, sample_user):
    """Test successful content generation."""
    # Arrange
    user_id = sample_user.id
    
    # Act
    result = await content_service.generate_content(user_id)
    
    # Assert
    assert result is not None
    assert 'content' in result
    assert len(result['content']) <= 280
    assert result['user_id'] == user_id

@pytest.mark.asyncio
async def test_generate_content_no_style_profile(content_service):
    """Test content generation fails without style profile."""
    # Arrange
    user_id = "nonexistent_user"
    
    # Act & Assert
    with pytest.raises(ValueError, match="No style profile found"):
        await content_service.generate_content(user_id)
```

### Integration Test Example
```python
# tests/integration/test_content_generation.py
import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_content_generation_workflow(
    async_client: AsyncClient,
    authenticated_user,
    db_session
):
    """Test complete content generation workflow."""
    # Step 1: Upload style samples
    response = await async_client.post(
        "/api/v1/style/upload",
        files={"archive": sample_archive},
        headers=authenticated_user.headers
    )
    assert response.status_code == 200
    
    # Step 2: Generate content
    response = await async_client.post(
        "/api/v1/content/generate",
        json={"topic": "AI trends"},
        headers=authenticated_user.headers
    )
    assert response.status_code == 200
    data = response.json()
    assert 'content' in data
    
    # Step 3: Verify content in queue
    response = await async_client.get(
        "/api/v1/content/queue",
        headers=authenticated_user.headers
    )
    assert response.status_code == 200
    queue = response.json()
    assert len(queue) > 0
```

### Test Fixtures
```python
# tests/conftest.py
import pytest
import asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from app.main import app
from app.core.database import Base

@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
async def db_session():
    """Create test database session."""
    engine = create_async_engine("postgresql+asyncpg://test:test@localhost/test_db")
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with AsyncSession(engine) as session:
        yield session
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture
async def async_client():
    """Create async HTTP client."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client

@pytest.fixture
def sample_user(db_session):
    """Create sample user for testing."""
    from app.models.user import User
    user = User(
        username="testuser",
        email="test@example.com",
        password_hash="hashed_password"
    )
    db_session.add(user)
    db_session.commit()
    return user
```

### Running Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/unit/test_services/test_content_service.py

# Run tests matching pattern
pytest -k "test_content"

# Run with verbose output
pytest -v

# Run in parallel
pytest -n auto
```

## Frontend Testing (Next.js + Bun)

### Test Framework Stack
```bash
# Install with Bun
bun add -d vitest @testing-library/react @testing-library/jest-dom
bun add -d @testing-library/user-event @playwright/test
bun add -d msw  # Mock Service Worker for API mocking
```

### Test Structure
```
frontend/
├── src/
│   └── features/
│       └── content/
│           ├── components/
│           │   ├── ContentForm.tsx
│           │   └── ContentForm.test.tsx
│           ├── hooks/
│           │   ├── useContent.ts
│           │   └── useContent.test.ts
│           └── api/
│               ├── content-api.ts
│               └── content-api.test.ts
│
└── tests/
    ├── unit/
    ├── integration/
    └── e2e/
        └── content-workflow.spec.ts
```

### Component Test Example
```typescript
// src/features/content/components/ContentForm.test.tsx
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi } from 'vitest'
import { ContentForm } from './ContentForm'

describe('ContentForm', () => {
  it('generates content on form submission', async () => {
    // Arrange
    const mockGenerate = vi.fn()
    const user = userEvent.setup()
    
    render(<ContentForm onGenerate={mockGenerate} />)
    
    // Act
    const input = screen.getByLabelText('Topic')
    await user.type(input, 'AI trends')
    
    const button = screen.getByRole('button', { name: /generate/i })
    await user.click(button)
    
    // Assert
    await waitFor(() => {
      expect(mockGenerate).toHaveBeenCalledWith('AI trends')
    })
  })
  
  it('displays error message on failure', async () => {
    // Arrange
    const mockGenerate = vi.fn().mockRejectedValue(new Error('API error'))
    
    render(<ContentForm onGenerate={mockGenerate} />)
    
    // Act
    const button = screen.getByRole('button', { name: /generate/i })
    await userEvent.click(button)
    
    // Assert
    await waitFor(() => {
      expect(screen.getByText(/error/i)).toBeInTheDocument()
    })
  })
})
```

### Hook Test Example
```typescript
// src/features/content/hooks/useContent.test.ts
import { renderHook, waitFor } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { useContent } from './useContent'

describe('useContent', () => {
  it('fetches content successfully', async () => {
    // Arrange
    const mockData = { content: 'Test tweet', tone: 'professional' }
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => mockData
    })
    
    // Act
    const { result } = renderHook(() => useContent('user123'))
    
    // Assert
    await waitFor(() => {
      expect(result.current.data).toEqual(mockData)
      expect(result.current.isLoading).toBe(false)
    })
  })
})
```

### E2E Test Example (Playwright)
```typescript
// tests/e2e/content-workflow.spec.ts
import { test, expect } from '@playwright/test'

test.describe('Content Generation Workflow', () => {
  test.beforeEach(async ({ page }) => {
    // Login
    await page.goto('/login')
    await page.fill('input[name="email"]', 'test@example.com')
    await page.fill('input[name="password"]', 'password')
    await page.click('button[type="submit"]')
    await expect(page).toHaveURL('/dashboard')
  })
  
  test('user can generate and approve content', async ({ page }) => {
    // Navigate to content generation
    await page.click('text=Generate Content')
    
    // Fill form
    await page.fill('input[name="topic"]', 'AI breakthroughs')
    await page.click('button:has-text("Generate")')
    
    // Wait for generation
    await expect(page.locator('.content-preview')).toBeVisible()
    
    // Approve content
    await page.click('button:has-text("Approve")')
    
    // Verify in queue
    await page.click('text=Content Queue')
    await expect(page.locator('text=AI breakthroughs')).toBeVisible()
  })
})
```

### Running Frontend Tests
```bash
# Run unit tests with Vitest
bun test

# Run with coverage
bun test --coverage

# Run in watch mode
bun test --watch

# Run E2E tests with Playwright
bun playwright test

# Run E2E in headed mode
bun playwright test --headed

# Run specific test file
bun test src/features/content/components/ContentForm.test.tsx
```

## API Mocking

### MSW Setup
```typescript
// tests/mocks/handlers.ts
import { http, HttpResponse } from 'msw'

export const handlers = [
  http.post('/api/v1/content/generate', () => {
    return HttpResponse.json({
      content: 'Generated tweet content',
      tone: 'professional',
      topics: ['AI', 'technology']
    })
  }),
  
  http.get('/api/v1/content/queue', () => {
    return HttpResponse.json([
      {
        id: '1',
        content: 'Queued tweet',
        scheduledFor: new Date().toISOString()
      }
    ])
  })
]

// tests/mocks/server.ts
import { setupServer } from 'msw/node'
import { handlers } from './handlers'

export const server = setupServer(...handlers)
```

## Test Data Management

### Factories
```python
# tests/factories.py
from faker import Faker
from app.models.user import User
from app.models.tweet import Tweet

fake = Faker()

class UserFactory:
    @staticmethod
    def create(**kwargs):
        defaults = {
            'username': fake.user_name(),
            'email': fake.email(),
            'password_hash': 'hashed_password'
        }
        defaults.update(kwargs)
        return User(**defaults)

class TweetFactory:
    @staticmethod
    def create(**kwargs):
        defaults = {
            'content': fake.text(max_nb_chars=280),
            'tone': 'professional',
            'topics': ['technology']
        }
        defaults.update(kwargs)
        return Tweet(**defaults)
```

## Performance Testing

### Load Testing with Locust
```python
# tests/performance/locustfile.py
from locust import HttpUser, task, between

class XTwinUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        """Login before tests."""
        response = self.client.post("/api/v1/auth/login", json={
            "email": "test@example.com",
            "password": "password"
        })
        self.token = response.json()["access_token"]
        self.client.headers.update({"Authorization": f"Bearer {self.token}"})
    
    @task(3)
    def view_dashboard(self):
        self.client.get("/api/v1/analytics/stats")
    
    @task(1)
    def generate_content(self):
        self.client.post("/api/v1/content/generate", json={
            "topic": "AI trends"
        })
```

Run load tests:
```bash
locust -f tests/performance/locustfile.py --host=http://localhost:8000
```

## CI/CD Integration

### GitHub Actions Workflow
```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: pgvector/pgvector:pg15
        env:
          POSTGRES_PASSWORD: test
          POSTGRES_DB: test_db
        ports:
          - 5432:5432
      
      redis:
        image: redis:7-alpine
        ports:
          - 6379:6379
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          python -m venv venv
          source venv/bin/activate
          pip install -r requirements.txt -r requirements-dev.txt
      
      - name: Run tests
        run: |
          source venv/bin/activate
          pytest --cov=app --cov-report=xml
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
  
  frontend-tests:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Setup Bun
        uses: oven-sh/setup-bun@v1
      
      - name: Install dependencies
        run: bun install
        working-directory: ./frontend
      
      - name: Run tests
        run: bun test --coverage
        working-directory: ./frontend
      
      - name: Run E2E tests
        run: bun playwright test
        working-directory: ./frontend
```

## Test Coverage Goals

### Coverage Targets
- Overall: >80%
- Critical paths: >95%
- New features: >90%
- Bug fixes: 100% (regression tests)

### Coverage Reports
```bash
# Backend
pytest --cov=app --cov-report=html
open htmlcov/index.html

# Frontend
bun test --coverage
open coverage/index.html
```

## Testing Checklist

Before merging:
- [ ] All tests pass locally
- [ ] Coverage meets targets
- [ ] No flaky tests
- [ ] E2E tests pass
- [ ] Performance tests pass (if applicable)
- [ ] Tests added for new features
- [ ] Tests added for bug fixes
- [ ] Test data cleaned up
- [ ] No test dependencies on external services

## References

Related documentation:
- [Coding Standards](.kiro/steering/coding-standards.md) - Code quality guidelines
- [Development Workflow](.kiro/steering/development-workflow.md) - Development process
- [Architecture](../docs/architecture.md) - System architecture
- [Implementation Guide](../docs/implementation-guide.md) - Build instructions
