---
inclusion: auto
---

# Project Initialization Guide

## CRITICAL RULE: Always Use Official Commands

Never manually create project structures. Always use official CLI tools and commands provided by the framework/tool maintainers.

## Frontend Initialization (Next.js + Bun)

### Step 1: Install Bun (if not installed)
```bash
# Windows (PowerShell)
powershell -c "irm bun.sh/install.ps1 | iex"

# Linux/Mac
curl -fsSL https://bun.sh/install | bash

# Verify installation
bun --version
```

### Step 2: Initialize Next.js Project
```bash
# Official Next.js initialization with Bun
bun create next-app@latest frontend --typescript --tailwind --app --src-dir --import-alias "@/*" --no-git

# Flags explained:
# --typescript: Enable TypeScript
# --tailwind: Include Tailwind CSS
# --app: Use App Router (not Pages Router)
# --src-dir: Use src/ directory
# --import-alias "@/*": Set import alias
# --no-git: Don't initialize git (we already have it)
```

**What this creates**:
- Next.js 16+ (latest stable)
- TypeScript 5.9+ configured
- Tailwind CSS 4.2+ configured
- App Router structure
- ESLint configured
- PostCSS configured
- All dependencies installed

### Step 3: Add Custom Directories
```bash
cd frontend

# Add feature-based architecture folders
New-Item -ItemType Directory -Force -Path src/features
New-Item -ItemType Directory -Force -Path src/components/ui
New-Item -ItemType Directory -Force -Path src/components/layout

# Add test directories
New-Item -ItemType Directory -Force -Path tests/unit
New-Item -ItemType Directory -Force -Path tests/integration
New-Item -ItemType Directory -Force -Path tests/e2e
```

### Step 4: Install Additional Dependencies
```bash
# Testing
bun add -d vitest @testing-library/react @testing-library/jest-dom @testing-library/user-event
bun add -d @vitejs/plugin-react @playwright/test

# State Management
bun add zustand

# Data Fetching
bun add @tanstack/react-query

# Forms
bun add react-hook-form zod @hookform/resolvers

# UI Components (shadcn/ui)
bunx shadcn@latest init

# Charts
bun add recharts

# WebSocket
bun add socket.io-client
```

### Step 5: Create Configuration Files
```bash
# Create .env.example
# Create vitest.config.ts
# Create tests/setup.ts
# See files in repository
```

## Backend Initialization (Python + FastAPI)

### Step 1: Verify Python Version
```bash
# Check Python version (must be 3.11+)
python --version

# If not 3.11+, install from python.org
```

### Step 2: Create Virtual Environment
```bash
cd backend

# Create virtual environment (OFFICIAL METHOD)
python -m venv venv

# Activate virtual environment
# Windows PowerShell:
.\venv\Scripts\Activate.ps1

# Windows CMD:
venv\Scripts\activate.bat

# Linux/Mac:
source venv/bin/activate

# Verify activation (should show venv path)
which python  # Linux/Mac
where python  # Windows
```

### Step 3: Create Requirements Files
```bash
# Create requirements.txt (see repository for full list)
# Create requirements-dev.txt
```

### Step 4: Install Dependencies
```bash
# Ensure venv is activated
pip install --upgrade pip

# Install production dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -r requirements-dev.txt
```

### Step 5: Initialize Alembic (Official Command)
```bash
# Initialize Alembic for database migrations
alembic init alembic

# This creates:
# - alembic/ directory
# - alembic.ini configuration file
# - alembic/env.py
# - alembic/script.py.mako template
```

### Step 6: Create Directory Structure
```bash
# Create app directories
New-Item -ItemType Directory -Force -Path app/core
New-Item -ItemType Directory -Force -Path app/models
New-Item -ItemType Directory -Force -Path app/schemas
New-Item -ItemType Directory -Force -Path app/features
New-Item -ItemType Directory -Force -Path app/tasks
New-Item -ItemType Directory -Force -Path app/utils

# Create test directories
New-Item -ItemType Directory -Force -Path tests/unit
New-Item -ItemType Directory -Force -Path tests/integration
New-Item -ItemType Directory -Force -Path tests/e2e
New-Item -ItemType Directory -Force -Path tests/fixtures

# Create scripts directory
New-Item -ItemType Directory -Force -Path scripts
```

### Step 7: Create Configuration Files
```bash
# Create .env.example
# Create pyproject.toml
# Create pytest.ini
# See files in repository
```

## Database Initialization (Docker)

### Step 1: Create docker-compose.yml
```yaml
version: '3.8'

services:
  postgres:
    image: pgvector/pgvector:pg15
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
      POSTGRES_DB: xtwin
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

### Step 2: Start Services
```bash
# Start PostgreSQL and Redis
docker-compose up -d

# Verify services are running
docker-compose ps

# Check logs if needed
docker-compose logs postgres
docker-compose logs redis
```

### Step 3: Run Initial Migration
```bash
cd backend

# Ensure venv is activated
# Create initial migration
alembic revision --autogenerate -m "initial_schema"

# Review the migration file in alembic/versions/

# Apply migration
alembic upgrade head
```

## Infrastructure Initialization

### Docker Configuration
```bash
# Create Dockerfile for backend
# Create Dockerfile for frontend
# Create docker-compose.prod.yml
# See files in repository
```

### Git Configuration
```bash
# Initialize git (if not already done)
git init

# Create .gitignore files
# backend/.gitignore
# frontend/.gitignore
# .gitignore (root)

# Initial commit
git add .
git commit -m "feat: initial project setup"
```

## Verification Checklist

### Frontend Verification
```bash
cd frontend

# Check Bun version
bun --version

# Check Next.js version
bun run next --version

# Start dev server
bun run dev

# Should see: http://localhost:3000
# Should see: Next.js welcome page
```

### Backend Verification
```bash
cd backend

# Check Python version (in venv)
python --version

# Check installed packages
pip list

# Check FastAPI
python -c "import fastapi; print(fastapi.__version__)"

# Check database connection
python -c "import asyncpg; print('asyncpg installed')"
```

### Database Verification
```bash
# Check PostgreSQL
docker exec -it xtwin-agent-postgres-1 psql -U postgres -d xtwin -c "SELECT version();"

# Check pgvector extension
docker exec -it xtwin-agent-postgres-1 psql -U postgres -d xtwin -c "SELECT * FROM pg_extension WHERE extname = 'vector';"

# Check Redis
docker exec -it xtwin-agent-redis-1 redis-cli ping
# Should return: PONG
```

## Common Issues and Solutions

### Issue: Bun not found
**Solution**:
```bash
# Reinstall Bun
powershell -c "irm bun.sh/install.ps1 | iex"

# Add to PATH if needed
# Windows: Add C:\Users\<username>\.bun\bin to PATH
```

### Issue: Python venv not activating
**Solution**:
```bash
# Windows PowerShell execution policy
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then activate again
.\venv\Scripts\Activate.ps1
```

### Issue: Docker containers not starting
**Solution**:
```bash
# Check Docker is running
docker --version

# Remove old containers
docker-compose down -v

# Start fresh
docker-compose up -d
```

### Issue: Port already in use
**Solution**:
```bash
# Find process using port (Windows)
netstat -ano | findstr :3000
netstat -ano | findstr :8000

# Kill process
taskkill /PID <process_id> /F

# Or change port in configuration
```

### Issue: Alembic migration fails
**Solution**:
```bash
# Check database connection
docker-compose ps

# Check alembic.ini database URL
# Should match docker-compose.yml

# Drop and recreate database
docker-compose down -v
docker-compose up -d
alembic upgrade head
```

## Official Documentation Links

### Frontend
- **Next.js**: https://nextjs.org/docs
- **Bun**: https://bun.sh/docs
- **React**: https://react.dev
- **Tailwind CSS**: https://tailwindcss.com/docs
- **TypeScript**: https://www.typescriptlang.org/docs

### Backend
- **Python**: https://docs.python.org/3/
- **FastAPI**: https://fastapi.tiangolo.com
- **Pydantic**: https://docs.pydantic.dev
- **SQLAlchemy**: https://docs.sqlalchemy.org
- **Alembic**: https://alembic.sqlalchemy.org
- **Celery**: https://docs.celeryq.dev

### Database
- **PostgreSQL**: https://www.postgresql.org/docs/
- **pgvector**: https://github.com/pgvector/pgvector
- **Redis**: https://redis.io/docs/

### Tools
- **Docker**: https://docs.docker.com
- **Git**: https://git-scm.com/doc

## Best Practices

1. **Always use official commands** - Don't manually create structures
2. **Read official documentation** - When in doubt, check official docs
3. **Use latest stable versions** - Stay current with 2026 standards
4. **Verify after each step** - Don't proceed if something fails
5. **Keep dependencies updated** - Regular updates for security
6. **Document custom changes** - If you deviate, document why

## References

Related documentation:
- [Coding Standards](.kiro/steering/coding-standards.md)
- [Project Structure](.kiro/steering/project-structure.md)
- [Development Workflow](.kiro/steering/development-workflow.md)
- [Implementation Plan](../IMPLEMENTATION_PLAN.md)
