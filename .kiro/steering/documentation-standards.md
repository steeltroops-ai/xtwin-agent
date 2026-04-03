---
inclusion: auto
---

# Documentation Standards

## Professional Documentation Guidelines

### NO EMOJIS IN PROFESSIONAL DOCUMENTATION

**CRITICAL RULE**: Do not use emojis in any professional documentation, code, or scripts unless absolutely critical for industry-standard purposes (e.g., conventional commit types, specific tool outputs).

**Prohibited Locations**:
- Technical documentation (README, guides, API docs)
- Code comments
- Commit messages
- Setup scripts
- Configuration files
- Error messages
- Log messages
- User-facing text

**Acceptable Use Cases** (rare):
- Industry-standard conventions where emojis are part of the specification
- Third-party tool outputs that include emojis by default
- When documenting emoji-related functionality

### Writing Style

**Professional Tone**:
- Clear, concise, technical language
- No casual expressions or decorative elements
- Focus on facts and instructions
- Use proper technical terminology

**Structure**:
- Use markdown headers for organization
- Use bullet points and numbered lists
- Use code blocks for examples
- Use tables for structured data
- Use blockquotes for important notes

**Formatting**:
```markdown
# Main Title

## Section Title

### Subsection

- Bullet point
- Another point

1. Numbered step
2. Next step

**Bold** for emphasis
`code` for inline code
```

### Documentation Types

**README Files**:
- Project overview
- Installation instructions
- Usage examples
- Configuration details
- Contributing guidelines

**API Documentation**:
- Endpoint descriptions
- Request/response formats
- Authentication requirements
- Error codes
- Examples

**Setup Guides**:
- Prerequisites
- Step-by-step instructions
- Verification steps
- Troubleshooting
- Common issues

**Architecture Documentation**:
- System design
- Component descriptions
- Data flow diagrams
- Technology choices
- Design decisions

### Code Comments

**Good Comments**:
```python
# Calculate user engagement score based on interactions
def calculate_engagement(user_id: int) -> float:
    pass

# FIXME: This query is slow with large datasets
# TODO: Add caching layer
```

**Bad Comments**:
```python
# Calculate engagement score
def calculate_engagement(user_id: int) -> float:
    pass
```

### Commit Messages

Follow conventional commits without emojis:

```
feat(auth): add JWT token refresh endpoint
fix(database): resolve connection pool exhaustion
docs(api): update authentication examples
refactor(content): extract generation logic to service
test(auth): add integration tests for login flow
perf(db): optimize vector similarity queries
```

### Error Messages

**Good Error Messages**:
```python
raise ValidationError("Email address is invalid")
raise AuthenticationError("Invalid credentials")
raise DatabaseError("Connection timeout after 30 seconds")
```

**Bad Error Messages**:
```python
raise ValidationError("Oops! Email is wrong")
raise AuthenticationError("Login failed :(")
```

### Log Messages

**Structured Logging**:
```python
logger.info("user_registered", user_id=user.id, email=user.email)
logger.warning("login_failed", email=email, reason="invalid_password")
logger.error("database_connection_failed", error=str(e))
```

### Documentation Checklist

- [ ] No emojis used
- [ ] Professional tone throughout
- [ ] Clear and concise language
- [ ] Proper markdown formatting
- [ ] Code examples included
- [ ] Error cases documented
- [ ] Prerequisites listed
- [ ] Troubleshooting section included

### Examples

**Professional Documentation**:
```markdown
# Authentication System

## Overview

The authentication system uses JWT tokens for stateless authentication.

## Installation

1. Install dependencies
2. Configure environment variables
3. Run database migrations

## Usage

```python
from app.core.security import jwt_handler

token = jwt_handler.create_access_token(subject=user_id)
```

## Configuration

Set the following environment variables:

- SECRET_KEY: JWT signing key
- ACCESS_TOKEN_EXPIRE_MINUTES: Token expiration time
```

**Unprofessional Documentation** (DO NOT USE):
```markdown
# Authentication System

## Overview

The auth system is super cool and uses JWT tokens!

## Installation

1. Install dependencies
2. Set up your env vars
3. Run migrations

## Usage

Just use the jwt_handler like this:

```python
token = jwt_handler.create_access_token(subject=user_id)
```

Easy peasy!
```

### References

- [Google Developer Documentation Style Guide](https://developers.google.com/style)
- [Microsoft Writing Style Guide](https://docs.microsoft.com/en-us/style-guide/)
- [Conventional Commits](https://www.conventionalcommits.org/)
