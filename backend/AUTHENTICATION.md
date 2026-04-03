# Authentication System

## Overview

The XTwin Agent uses JWT (JSON Web Tokens) for stateless authentication. The system includes:

- User registration with email verification
- Secure password hashing with bcrypt
- JWT access and refresh tokens
- Token-based authentication for API endpoints
- Password change functionality
- Credential encryption for sensitive data

## Architecture

### Components

1. **Security Module** (`app/core/security.py`)
   - Password hashing (bcrypt)
   - Credential encryption (Fernet)
   - JWT token generation and validation

2. **Auth Service** (`app/features/auth/service.py`)
   - User registration logic
   - Login authentication
   - Token refresh
   - Password management

3. **Auth Router** (`app/features/auth/router.py`)
   - API endpoints for authentication
   - Request/response handling
   - Error handling

4. **Auth Dependencies** (`app/features/auth/dependencies.py`)
   - FastAPI dependency injection
   - Current user extraction
   - Permission checking

## API Endpoints

### POST /v1/auth/register

Register a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "username": "username",
  "password": "SecurePass123!",
  "full_name": "John Doe"
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "full_name": "John Doe",
  "is_active": true,
  "is_superuser": false
}
```

**Validation Rules:**
- Email: Valid email format
- Username: 3-50 characters, alphanumeric + underscore
- Password: Minimum 8 characters, at least one uppercase, one lowercase, one digit

### POST /v1/auth/login

Authenticate and receive tokens.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### POST /v1/auth/refresh

Refresh access token using refresh token.

**Request Body:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### GET /v1/auth/me

Get current user information.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "full_name": "John Doe",
  "is_active": true,
  "is_superuser": false
}
```

### POST /v1/auth/change-password

Change user password.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "current_password": "OldPass123!",
  "new_password": "NewPass123!"
}
```

**Response (204 No Content)**

### POST /v1/auth/logout

Logout user (client-side token disposal).

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (204 No Content)**

## Token Structure

### Access Token

- **Type**: `access`
- **Expiration**: 30 minutes (configurable)
- **Purpose**: API authentication
- **Claims**:
  - `sub`: User ID
  - `type`: "access"
  - `exp`: Expiration timestamp
  - `iat`: Issued at timestamp

### Refresh Token

- **Type**: `refresh`
- **Expiration**: 7 days (configurable)
- **Purpose**: Obtaining new access tokens
- **Claims**:
  - `sub`: User ID
  - `type`: "refresh"
  - `exp`: Expiration timestamp
  - `iat`: Issued at timestamp

## Security Features

### Password Hashing

- **Algorithm**: bcrypt
- **Salt**: Automatically generated per password
- **Rounds**: 12 (default bcrypt)

```python
from app.core.security import password_hasher

# Hash password
hashed = password_hasher.hash_password("SecurePass123!")

# Verify password
is_valid = password_hasher.verify_password("SecurePass123!", hashed)
```

### Credential Encryption

Sensitive credentials (Twitter API keys) are encrypted at rest using Fernet (symmetric encryption).

```python
from app.core.security import credential_encryption

# Encrypt
encrypted = credential_encryption.encrypt("sensitive_api_key")

# Decrypt
decrypted = credential_encryption.decrypt(encrypted)
```

### JWT Tokens

- **Algorithm**: HS256
- **Secret Key**: From environment variable
- **Validation**: Signature, expiration, token type

```python
from app.core.security import jwt_handler

# Create token
token = jwt_handler.create_access_token(subject=user_id)

# Decode token
payload = jwt_handler.decode_token(token)

# Verify token type
jwt_handler.verify_token_type(payload, "access")
```

## Usage in Endpoints

### Protecting Endpoints

Use FastAPI dependencies to protect endpoints:

```python
from fastapi import APIRouter, Depends
from app.features.auth.dependencies import CurrentActiveUser

router = APIRouter()

@router.get("/protected")
async def protected_endpoint(current_user: CurrentActiveUser):
    return {"user_id": current_user.id}
```

### Dependency Types

1. **CurrentUser**: Any authenticated user
2. **CurrentActiveUser**: Active users only
3. **CurrentSuperUser**: Superusers only

```python
from app.features.auth.dependencies import (
    CurrentUser,
    CurrentActiveUser,
    CurrentSuperUser,
)

@router.get("/any-user")
async def any_user(user: CurrentUser):
    pass

@router.get("/active-only")
async def active_only(user: CurrentActiveUser):
    pass

@router.get("/admin-only")
async def admin_only(user: CurrentSuperUser):
    pass
```

## Client Integration

### Registration Flow

```typescript
// Register new user
const response = await fetch('http://localhost:8000/v1/auth/register', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    email: 'user@example.com',
    username: 'username',
    password: 'SecurePass123!',
  }),
});

const user = await response.json();
```

### Login Flow

```typescript
// Login
const response = await fetch('http://localhost:8000/v1/auth/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    email: 'user@example.com',
    password: 'SecurePass123!',
  }),
});

const { access_token, refresh_token } = await response.json();

// Store tokens
localStorage.setItem('access_token', access_token);
localStorage.setItem('refresh_token', refresh_token);
```

### Authenticated Requests

```typescript
// Make authenticated request
const accessToken = localStorage.getItem('access_token');

const response = await fetch('http://localhost:8000/v1/auth/me', {
  headers: {
    'Authorization': `Bearer ${accessToken}`,
  },
});

const user = await response.json();
```

### Token Refresh

```typescript
// Refresh token when access token expires
const refreshToken = localStorage.getItem('refresh_token');

const response = await fetch('http://localhost:8000/v1/auth/refresh', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    refresh_token: refreshToken,
  }),
});

const { access_token, refresh_token: new_refresh_token } = await response.json();

// Update stored tokens
localStorage.setItem('access_token', access_token);
localStorage.setItem('refresh_token', new_refresh_token);
```

## Error Handling

### Common Error Responses

**400 Bad Request** - Validation error
```json
{
  "detail": "User with this email already exists"
}
```

**401 Unauthorized** - Authentication failed
```json
{
  "detail": "Invalid email or password"
}
```

**403 Forbidden** - Insufficient permissions
```json
{
  "detail": "Not enough permissions"
}
```

**500 Internal Server Error** - Server error
```json
{
  "detail": "Registration failed"
}
```

## Configuration

### Environment Variables

```env
# Security
SECRET_KEY=your-secret-key-here-min-32-chars
DATABASE_ENCRYPTION_KEY=your-encryption-key-32-chars
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

### Generate Keys

```bash
# Generate SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Generate DATABASE_ENCRYPTION_KEY
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## Testing

### Unit Tests

```bash
# Run security tests
pytest tests/unit/test_security.py -v

# Test password hashing
pytest tests/unit/test_security.py::TestPasswordHasher -v

# Test JWT handling
pytest tests/unit/test_security.py::TestJWTHandler -v
```

### Integration Tests

```bash
# Run auth integration tests
pytest tests/integration/test_auth.py -v

# Test registration
pytest tests/integration/test_auth.py::test_register_user_success -v

# Test login
pytest tests/integration/test_auth.py::test_login_success -v
```

## Best Practices

### Security

1. **Never log passwords or tokens**
2. **Use HTTPS in production**
3. **Rotate secret keys periodically**
4. **Implement rate limiting on auth endpoints**
5. **Consider token blacklisting for logout**
6. **Use secure password requirements**
7. **Implement account lockout after failed attempts**

### Token Management

1. **Store tokens securely** (httpOnly cookies or secure storage)
2. **Refresh tokens before expiration**
3. **Clear tokens on logout**
4. **Validate token on every request**
5. **Use short-lived access tokens**

### Error Handling

1. **Don't reveal user existence** (same error for wrong email/password)
2. **Log authentication failures**
3. **Rate limit failed attempts**
4. **Return generic error messages**

## Production Considerations

### Token Blacklisting

For production, implement token blacklisting using Redis:

```python
# Store revoked tokens in Redis
await redis.setex(f"revoked:{token}", expiration_seconds, "1")

# Check if token is revoked
is_revoked = await redis.exists(f"revoked:{token}")
```

### Rate Limiting

Implement rate limiting on authentication endpoints:

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@router.post("/login")
@limiter.limit("5/minute")
async def login(...):
    pass
```

### Account Security

1. **Email verification** on registration
2. **Password reset** via email
3. **Two-factor authentication** (2FA)
4. **Account lockout** after failed attempts
5. **Security notifications** for suspicious activity

## References

- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)
- [JWT.io](https://jwt.io/)
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [bcrypt](https://github.com/pyca/bcrypt/)
- [python-jose](https://github.com/mpdavis/python-jose)

