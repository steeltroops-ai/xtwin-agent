# Database Setup Guide

## Quick Start

### 1. Start Docker Services

```bash
# From project root
docker-compose up -d

# Verify services are running
docker-compose ps

# Check logs
docker-compose logs postgres
docker-compose logs redis
```

### 2. Create Python Virtual Environment

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Activate (Windows CMD)
.\venv\Scripts\activate.bat

# Activate (Linux/Mac)
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt -r requirements-dev.txt
```

### 4. Generate Secret Keys

```bash
# Generate SECRET_KEY
python -c "import secrets; print('SECRET_KEY=' + secrets.token_urlsafe(32))"

# Generate DATABASE_ENCRYPTION_KEY
python -c "import secrets; print('DATABASE_ENCRYPTION_KEY=' + secrets.token_urlsafe(32))"
```

### 5. Create .env File

```bash
# Copy example
cp .env.example .env

# Edit .env and add your generated keys
# Update OPENAI_API_KEY with your actual key
```

### 6. Run Migrations

```bash
# Apply migrations
alembic upgrade head

# Verify migration
alembic current
```

### 7. Verify Setup

```bash
# Run integration tests
pytest tests/integration/test_database.py -v

# Run all tests
pytest -v
```

## Database Connection Details

### PostgreSQL
- **Host**: localhost
- **Port**: 5432
- **Database**: xtwin_db
- **User**: xtwin
- **Password**: xtwin_dev_password (change in production!)
- **Extensions**: pgvector

### Redis
- **Host**: localhost
- **Port**: 6379
- **Database**: 0

## Common Commands

### Docker Management

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# Stop and remove volumes (WARNING: deletes data)
docker-compose down -v

# View logs
docker-compose logs -f postgres
docker-compose logs -f redis

# Restart a service
docker-compose restart postgres
```

### Database Management

```bash
# Connect to PostgreSQL
docker exec -it xtwin-postgres psql -U xtwin -d xtwin_db

# Useful SQL commands
\dt              # List tables
\d users         # Describe users table
\q               # Quit

# Backup database
docker exec xtwin-postgres pg_dump -U xtwin xtwin_db > backup.sql

# Restore database
docker exec -i xtwin-postgres psql -U xtwin xtwin_db < backup.sql
```

### Alembic Migrations

```bash
# Create new migration (auto-generate)
alembic revision --autogenerate -m "description"

# Create empty migration
alembic revision -m "description"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# Show current version
alembic current

# Show migration history
alembic history

# Show SQL without applying
alembic upgrade head --sql
```

### Redis Management

```bash
# Connect to Redis
docker exec -it xtwin-redis redis-cli

# Useful Redis commands
PING             # Test connection
KEYS *           # List all keys
FLUSHALL         # Clear all data (WARNING)
INFO             # Server info
```

## Troubleshooting

### PostgreSQL Connection Issues

```bash
# Check if container is running
docker-compose ps

# Check logs
docker-compose logs postgres

# Restart PostgreSQL
docker-compose restart postgres

# Verify pgvector extension
docker exec -it xtwin-postgres psql -U xtwin -d xtwin_db -c "SELECT * FROM pg_extension WHERE extname = 'vector';"
```

### Migration Issues

```bash
# Check current version
alembic current

# Check if database is in sync
alembic check

# Force stamp to specific version (use with caution)
alembic stamp head

# Rollback and reapply
alembic downgrade -1
alembic upgrade head
```

### Redis Connection Issues

```bash
# Test Redis connection
docker exec -it xtwin-redis redis-cli PING

# Check Redis logs
docker-compose logs redis

# Restart Redis
docker-compose restart redis
```

### Port Conflicts

If ports 5432 or 6379 are already in use:

1. Edit `docker-compose.yml`
2. Change port mappings (e.g., `5433:5432`)
3. Update `DATABASE_URL` in `.env`
4. Restart services

## Production Considerations

### Security

1. **Change default passwords**:
   ```yaml
   # docker-compose.yml
   POSTGRES_PASSWORD: use-strong-password-here
   ```

2. **Use environment-specific .env files**:
   - `.env.development`
   - `.env.staging`
   - `.env.production`

3. **Encrypt credentials at rest**:
   - Use `DATABASE_ENCRYPTION_KEY` for sensitive data
   - Rotate keys periodically

### Performance

1. **Tune connection pool**:
   ```env
   DB_POOL_SIZE=20
   DB_MAX_OVERFLOW=40
   ```

2. **Enable connection pooling**:
   - Use PgBouncer for production
   - Configure max connections

3. **Optimize queries**:
   - Add indexes for frequently queried columns
   - Use EXPLAIN ANALYZE for slow queries

### Monitoring

1. **Enable query logging**:
   ```yaml
   # docker-compose.yml
   command: postgres -c log_statement=all
   ```

2. **Monitor connection pool**:
   - Check pool size and overflow
   - Monitor connection wait times

3. **Set up alerts**:
   - Database connection failures
   - High query latency
   - Disk space usage

## Database Schema

### Current Tables

1. **users**
   - User accounts
   - Email, username, authentication

2. **user_credentials**
   - Encrypted passwords
   - Twitter API credentials
   - One-to-one with users

3. **user_configs**
   - User preferences
   - Posting schedule
   - Content settings
   - One-to-one with users

### Future Tables

- tweets
- style_samples
- trends
- user_trend_scores
- interactions
- mutuals

## References

- [SQLAlchemy Async Documentation](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [pgvector Documentation](https://github.com/pgvector/pgvector)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Redis Documentation](https://redis.io/documentation)

