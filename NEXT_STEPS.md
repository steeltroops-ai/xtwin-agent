# Next Steps - Week 1, Day 3-4

## Current Status
✅ Backend foundation complete
✅ Frontend initialized
✅ Tests created
🔄 Ready for database setup

## Immediate Actions Required

### 1. Set Up Python Virtual Environment

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Verify activation
python --version
# Should show Python 3.11+

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Verify installations
pip list
```

### 2. Generate Secret Keys

```bash
# Generate SECRET_KEY
python -c "import secrets; print('SECRET_KEY=' + secrets.token_urlsafe(32))"

# Generate DATABASE_ENCRYPTION_KEY
python -c "import secrets; print('DATABASE_ENCRYPTION_KEY=' + secrets.token_urlsafe(32))"

# Copy output to .env file
```

### 3. Create Environment File

```bash
# Copy example
cp .env.example .env

# Edit .env and add:
# - Generated SECRET_KEY
# - Generated DATABASE_ENCRYPTION_KEY
# - Your OPENAI_API_KEY (if you have one, or use placeholder for now)
```

### 4. Create Docker Compose File

Create `docker-compose.yml` in project root:

```yaml
version: '3.8'

services:
  postgres:
    image: pgvector/pgvector:pg15
    container_name: xtwin-postgres
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
      POSTGRES_DB: xtwin
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    container_name: xtwin-redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

volumes:
  postgres_data:
  redis_data:
```

### 5. Start Docker Services

```bash
# Start services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs postgres
docker-compose logs redis

# Verify PostgreSQL
docker exec -it xtwin-postgres psql -U postgres -d xtwin -c "SELECT version();"

# Verify pgvector extension
docker exec -it xtwin-postgres psql -U postgres -d xtwin -c "CREATE EXTENSION IF NOT EXISTS vector;"
docker exec -it xtwin-postgres psql -U postgres -d xtwin -c "SELECT * FROM pg_extension WHERE extname = 'vector';"

# Verify Redis
docker exec -it xtwin-redis redis-cli ping
# Should return: PONG
```

### 6. Run Initial Tests

```bash
# Ensure venv is activated
cd backend

# Run tests
pytest -v

# Run with coverage
pytest -v --cov=app --cov-report=html

# View coverage report
# Open htmlcov/index.html in browser
```

## Expected Results

After completing these steps, you should have:

- ✅ Python virtual environment activated
- ✅ All dependencies installed
- ✅ Secret keys generated
- ✅ .env file configured
- ✅ PostgreSQL running with pgvector
- ✅ Redis running
- ✅ All tests passing
- ✅ Coverage report generated

## Troubleshooting

### Issue: Python venv not activating
```bash
# Windows PowerShell execution policy
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then try activating again
.\venv\Scripts\Activate.ps1
```

### Issue: Docker containers not starting
```bash
# Check Docker is running
docker --version

# Remove old containers
docker-compose down -v

# Start fresh
docker-compose up -d
```

### Issue: Port already in use
```bash
# Find process using port (Windows)
netstat -ano | findstr :5432
netstat -ano | findstr :6379

# Kill process or change port in docker-compose.yml
```

### Issue: Tests failing
```bash
# Check environment variables
python -c "from app.core.config import settings; print(settings.database_url)"

# Verify imports work
python -c "import fastapi; print(fastapi.__version__)"
python -c "import sqlalchemy; print(sqlalchemy.__version__)"
```

## After Completion

Once all steps are complete, proceed to:
1. Create `app/core/database.py`
2. Initialize Alembic
3. Create first migration
4. Continue with Week 1, Day 3-4 tasks

## Quick Command Reference

```bash
# Activate venv
cd backend
.\venv\Scripts\Activate.ps1

# Start services
docker-compose up -d

# Run tests
pytest -v --cov=app

# Stop services
docker-compose down

# View logs
docker-compose logs -f
```

## Files to Create Next

1. `docker-compose.yml` (root)
2. `backend/app/core/database.py`
3. `backend/alembic.ini`
4. `backend/alembic/env.py`
5. `backend/alembic/versions/001_initial_schema.py`

## Time Estimate

- Virtual environment setup: 10 minutes
- Docker setup: 15 minutes
- Testing: 10 minutes
- **Total**: ~35 minutes

---

**Status**: Ready to execute
**Next Document**: [PROGRESS.md](PROGRESS.md) (update after completion)
