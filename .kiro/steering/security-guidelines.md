---
inclusion: auto
---

# Security Guidelines

## Security Principles

### Defense in Depth
Multiple layers of security controls to protect against various attack vectors.

### Least Privilege
Grant minimum necessary permissions for each component and user.

### Secure by Default
Security features enabled by default, not opt-in.

### Zero Trust
Never trust, always verify. Validate all inputs and authenticate all requests.

## Authentication & Authorization

### Password Security
```python
# Use bcrypt for password hashing
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """Hash password using bcrypt."""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash."""
    return pwd_context.verify(plain_password, hashed_password)

# Password requirements
MIN_PASSWORD_LENGTH = 12
REQUIRE_UPPERCASE = True
REQUIRE_LOWERCASE = True
REQUIRE_DIGIT = True
REQUIRE_SPECIAL = True
```

### JWT Token Security
```python
from jose import jwt
from datetime import datetime, timedelta

SECRET_KEY = os.getenv("SECRET_KEY")  # 256-bit random key
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

def create_access_token(data: dict) -> str:
    """Create JWT access token."""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access"
    })
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(token: str) -> dict:
    """Verify and decode JWT token."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "access":
            raise ValueError("Invalid token type")
        return payload
    except jwt.JWTError:
        raise ValueError("Invalid token")
```

### API Key Management
```python
import secrets

def generate_api_key() -> str:
    """Generate secure API key."""
    return secrets.token_urlsafe(32)

def hash_api_key(api_key: str) -> str:
    """Hash API key for storage."""
    return pwd_context.hash(api_key)

# Store only hashed API keys in database
# Return plain key only once during creation
```

## Data Protection

### Encryption at Rest
```python
from cryptography.fernet import Fernet
import base64

class EncryptionService:
    def __init__(self):
        key = os.getenv("DATABASE_ENCRYPTION_KEY")
        # Key must be 32 bytes, base64 encoded
        self.cipher = Fernet(base64.urlsafe_b64encode(key.encode()[:32]))
    
    def encrypt(self, data: str) -> str:
        """Encrypt sensitive data."""
        return self.cipher.encrypt(data.encode()).decode()
    
    def decrypt(self, encrypted_data: str) -> str:
        """Decrypt sensitive data."""
        return self.cipher.decrypt(encrypted_data.encode()).decode()

# Encrypt before storing
encrypted_token = encryption_service.encrypt(twitter_token)
await db.execute(
    "INSERT INTO credentials (user_id, token_encrypted) VALUES ($1, $2)",
    user_id, encrypted_token
)

# Decrypt when needed
encrypted_token = await db.fetchval(
    "SELECT token_encrypted FROM credentials WHERE user_id = $1",
    user_id
)
twitter_token = encryption_service.decrypt(encrypted_token)
```

### Encryption in Transit
```python
# Force HTTPS in production
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware

if os.getenv("ENVIRONMENT") == "production":
    app.add_middleware(HTTPSRedirectMiddleware)

# TLS 1.3 configuration for Uvicorn
uvicorn.run(
    app,
    host="0.0.0.0",
    port=443,
    ssl_keyfile="/path/to/key.pem",
    ssl_certfile="/path/to/cert.pem",
    ssl_version=ssl.PROTOCOL_TLS_SERVER,
    ssl_ciphers="TLS_AES_256_GCM_SHA384:TLS_CHACHA20_POLY1305_SHA256"
)
```

### Sensitive Data Handling
```python
# Never log sensitive data
logger.info("User login", user_id=user.id)  # Good
logger.info("User login", password=password)  # BAD

# Mask sensitive data in responses
def mask_api_key(api_key: str) -> str:
    """Mask API key for display."""
    return f"{api_key[:8]}...{api_key[-4:]}"

# Clear sensitive data from memory
import gc
password = None
gc.collect()
```

## Input Validation

### Request Validation
```python
from pydantic import BaseModel, validator, Field
import re

class UserCreate(BaseModel):
    email: str = Field(..., max_length=255)
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=12)
    
    @validator('email')
    def validate_email(cls, v):
        """Validate email format."""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, v):
            raise ValueError('Invalid email format')
        return v.lower()
    
    @validator('username')
    def validate_username(cls, v):
        """Validate username format."""
        if not re.match(r'^[a-zA-Z0-9_-]+$', v):
            raise ValueError('Username can only contain letters, numbers, _ and -')
        return v
    
    @validator('password')
    def validate_password(cls, v):
        """Validate password strength."""
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain lowercase letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain digit')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain special character')
        return v
```

### SQL Injection Prevention
```python
# ALWAYS use parameterized queries
# Good - parameterized
await db.execute(
    "SELECT * FROM users WHERE email = $1",
    email
)

# BAD - string concatenation
await db.execute(
    f"SELECT * FROM users WHERE email = '{email}'"
)

# Use SQLAlchemy ORM when possible
from sqlalchemy import select
stmt = select(User).where(User.email == email)
result = await session.execute(stmt)
```

### XSS Prevention
```typescript
// Frontend - sanitize user input
import DOMPurify from 'dompurify'

function sanitizeHTML(dirty: string): string {
  return DOMPurify.sanitize(dirty, {
    ALLOWED_TAGS: ['b', 'i', 'em', 'strong'],
    ALLOWED_ATTR: []
  })
}

// Use textContent instead of innerHTML when possible
element.textContent = userInput  // Safe
element.innerHTML = userInput    // Dangerous

// React automatically escapes by default
<div>{userInput}</div>  // Safe
<div dangerouslySetInnerHTML={{__html: userInput}} />  // Dangerous
```

### CSRF Protection
```python
from fastapi_csrf_protect import CsrfProtect

@app.post("/api/v1/users")
async def create_user(
    user: UserCreate,
    csrf_protect: CsrfProtect = Depends()
):
    """Create user with CSRF protection."""
    await csrf_protect.validate_csrf(request)
    # Process request
```

## Rate Limiting

### API Rate Limiting
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.get("/api/v1/tweets")
@limiter.limit("100/hour")
async def get_tweets(request: Request):
    """Rate-limited endpoint."""
    pass

# Per-user rate limiting
@limiter.limit("10/minute", key_func=lambda: get_current_user().id)
async def generate_content(request: Request):
    """User-specific rate limit."""
    pass
```

### Distributed Rate Limiting
```python
import redis
from datetime import timedelta

class RateLimiter:
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
    
    async def check_limit(
        self,
        key: str,
        limit: int,
        window: int
    ) -> bool:
        """Check if request is within rate limit."""
        current = await self.redis.get(key)
        
        if current is None:
            await self.redis.setex(key, window, 1)
            return True
        
        if int(current) >= limit:
            return False
        
        await self.redis.incr(key)
        return True
```

## Security Headers

### HTTP Security Headers
```python
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.cors import CORSMiddleware

# Trusted hosts
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["xtwin.app", "*.xtwin.app"]
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://xtwin.app"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
    expose_headers=["X-Total-Count"],
    max_age=3600
)

# Security headers middleware
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["Content-Security-Policy"] = "default-src 'self'"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    return response
```

## Secrets Management

### Environment Variables
```bash
# .env (never commit)
DATABASE_URL=postgresql://user:pass@localhost/db
SECRET_KEY=<256-bit-random-key>
DATABASE_ENCRYPTION_KEY=<32-byte-key>
OPENAI_API_KEY=sk-...
TWITTER_API_KEY=...

# Generate secure keys
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Secrets in Production
```python
# Use cloud secrets manager
import boto3

def get_secret(secret_name: str) -> str:
    """Retrieve secret from AWS Secrets Manager."""
    client = boto3.client('secretsmanager')
    response = client.get_secret_value(SecretId=secret_name)
    return response['SecretString']

# Or use environment variables from secure source
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise ValueError("SECRET_KEY environment variable not set")
```

## Dependency Security

### Dependency Scanning
```bash
# Backend - scan for vulnerabilities
pip install safety
safety check

# Or use pip-audit
pip install pip-audit
pip-audit

# Frontend - scan with npm audit
bun audit
```

### Dependency Updates
```bash
# Keep dependencies updated
pip list --outdated
bun outdated

# Update with caution
pip install --upgrade package-name
bun update package-name

# Pin versions in production
# requirements.txt
fastapi==0.110.0  # Not fastapi>=0.110.0
```

## Logging & Monitoring

### Secure Logging
```python
import structlog

logger = structlog.get_logger()

# Good - log without sensitive data
logger.info("user_login", user_id=user.id, ip=request.client.host)

# BAD - logging sensitive data
logger.info("user_login", password=password, token=token)

# Sanitize before logging
def sanitize_for_logging(data: dict) -> dict:
    """Remove sensitive fields from log data."""
    sensitive_fields = ['password', 'token', 'api_key', 'secret']
    return {k: v for k, v in data.items() if k not in sensitive_fields}
```

### Security Event Monitoring
```python
class SecurityMonitor:
    async def log_security_event(
        self,
        event_type: str,
        user_id: str,
        details: dict
    ):
        """Log security-relevant events."""
        await db.execute("""
            INSERT INTO security_events 
            (event_type, user_id, details, ip_address, timestamp)
            VALUES ($1, $2, $3, $4, NOW())
        """, event_type, user_id, details, request.client.host)
        
        # Alert on critical events
        if event_type in ['failed_login_attempts', 'suspicious_activity']:
            await self.send_alert(event_type, details)

# Monitor for:
# - Failed login attempts
# - Unusual API usage patterns
# - Rate limit violations
# - Unauthorized access attempts
# - Data export requests
```

## Error Handling

### Secure Error Messages
```python
from fastapi import HTTPException

# Good - generic error message
raise HTTPException(
    status_code=401,
    detail="Invalid credentials"
)

# BAD - reveals too much information
raise HTTPException(
    status_code=401,
    detail=f"User {email} not found in database"
)

# Log detailed errors server-side
logger.error("authentication_failed", email=email, reason="user_not_found")
```

### Error Response Format
```python
class ErrorResponse(BaseModel):
    error: str
    message: str
    request_id: str
    
    # Never include in production
    # detail: str
    # stack_trace: str

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle all exceptions securely."""
    request_id = str(uuid.uuid4())
    
    # Log full error server-side
    logger.error(
        "unhandled_exception",
        request_id=request_id,
        error=str(exc),
        stack_trace=traceback.format_exc()
    )
    
    # Return generic error to client
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_server_error",
            "message": "An unexpected error occurred",
            "request_id": request_id
        }
    )
```

## Database Security

### Connection Security
```python
# Use SSL for database connections
DATABASE_URL = "postgresql://user:pass@host:5432/db?sslmode=require"

# Connection pooling with limits
from sqlalchemy.ext.asyncio import create_async_engine

engine = create_async_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=3600
)
```

### Query Security
```python
# Use ORM or parameterized queries
from sqlalchemy import select, and_

# Good
stmt = select(User).where(
    and_(
        User.email == email,
        User.is_active == True
    )
)

# Avoid dynamic SQL
# BAD
query = f"SELECT * FROM users WHERE email = '{email}'"
```

## File Upload Security

### Secure File Uploads
```python
from fastapi import UploadFile
import magic

ALLOWED_EXTENSIONS = {'.zip', '.json', '.csv'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

async def validate_upload(file: UploadFile):
    """Validate uploaded file."""
    # Check extension
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"File type {ext} not allowed")
    
    # Check file size
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)
    if size > MAX_FILE_SIZE:
        raise ValueError("File too large")
    
    # Verify MIME type
    content = await file.read(1024)
    file.file.seek(0)
    mime = magic.from_buffer(content, mime=True)
    if mime not in ['application/zip', 'application/json']:
        raise ValueError("Invalid file type")
    
    return True
```

## Security Checklist

### Pre-Deployment
- [ ] All secrets in environment variables
- [ ] Database credentials encrypted
- [ ] HTTPS enforced
- [ ] Security headers configured
- [ ] Rate limiting enabled
- [ ] Input validation implemented
- [ ] SQL injection prevention verified
- [ ] XSS prevention verified
- [ ] CSRF protection enabled
- [ ] Error messages sanitized
- [ ] Logging excludes sensitive data
- [ ] Dependencies scanned for vulnerabilities
- [ ] Authentication tested
- [ ] Authorization tested
- [ ] File upload validation implemented

### Regular Maintenance
- [ ] Rotate secrets quarterly
- [ ] Update dependencies monthly
- [ ] Review security logs weekly
- [ ] Scan for vulnerabilities weekly
- [ ] Review access logs daily
- [ ] Test backup restoration quarterly
- [ ] Security audit annually

## Incident Response

### Security Incident Process
1. Detect and confirm incident
2. Contain the threat
3. Investigate root cause
4. Remediate vulnerabilities
5. Document incident
6. Notify affected users (if required)
7. Implement preventive measures

### Incident Response Contacts
```python
SECURITY_CONTACTS = {
    "security_lead": "security@xtwin.app",
    "on_call": "+1-XXX-XXX-XXXX",
    "escalation": "cto@xtwin.app"
}
```

## Compliance

### GDPR Compliance
- Data encryption at rest and in transit
- User data export capability
- User data deletion capability
- Privacy policy published
- Cookie consent implemented
- Data processing agreements

### Data Retention
```python
# Implement data retention policies
async def cleanup_old_data():
    """Remove data past retention period."""
    # Delete old logs (90 days)
    await db.execute("""
        DELETE FROM logs 
        WHERE created_at < NOW() - INTERVAL '90 days'
    """)
    
    # Archive old tweets (1 year)
    await archive_old_tweets()
```

## References

Related documentation:
- [Security & Limits](../docs/security-and-limits.md) - Detailed security measures
- [Coding Standards](.kiro/steering/coding-standards.md) - Code security practices
- [Architecture](../docs/architecture.md) - Security architecture
- [Deployment](../docs/deployment.md) - Production security
