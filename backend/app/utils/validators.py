"""Data validation utilities."""

import re
from typing import Any


def validate_email(email: str) -> bool:
    """Validate email format.
    
    Args:
        email: Email address to validate
        
    Returns:
        True if valid, False otherwise
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_username(username: str) -> bool:
    """Validate username format.
    
    Args:
        username: Username to validate
        
    Returns:
        True if valid, False otherwise
    """
    # 3-50 characters, alphanumeric, underscore, hyphen
    pattern = r'^[a-zA-Z0-9_-]{3,50}$'
    return bool(re.match(pattern, username))


def validate_password_strength(password: str) -> tuple[bool, list[str]]:
    """Validate password strength.
    
    Args:
        password: Password to validate
        
    Returns:
        Tuple of (is_valid, list of error messages)
    """
    errors = []
    
    if len(password) < 12:
        errors.append("Password must be at least 12 characters long")
    
    if not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one uppercase letter")
    
    if not re.search(r'[a-z]', password):
        errors.append("Password must contain at least one lowercase letter")
    
    if not re.search(r'\d', password):
        errors.append("Password must contain at least one digit")
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append("Password must contain at least one special character")
    
    return len(errors) == 0, errors


def sanitize_input(value: str, max_length: int = 1000) -> str:
    """Sanitize user input.
    
    Args:
        value: Input string to sanitize
        max_length: Maximum allowed length
        
    Returns:
        Sanitized string
    """
    # Remove null bytes
    value = value.replace('\x00', '')
    
    # Trim whitespace
    value = value.strip()
    
    # Limit length
    if len(value) > max_length:
        value = value[:max_length]
    
    return value


def validate_tweet_content(content: str) -> tuple[bool, str | None]:
    """Validate tweet content.
    
    Args:
        content: Tweet content to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not content or not content.strip():
        return False, "Tweet content cannot be empty"
    
    if len(content) > 280:
        return False, "Tweet content exceeds 280 characters"
    
    return True, None


def validate_config_value(key: str, value: Any, constraints: dict[str, Any]) -> tuple[bool, str | None]:
    """Validate configuration value against constraints.
    
    Args:
        key: Configuration key
        value: Value to validate
        constraints: Validation constraints
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if "type" in constraints:
        expected_type = constraints["type"]
        if not isinstance(value, expected_type):
            return False, f"{key} must be of type {expected_type.__name__}"
    
    if "min" in constraints and value < constraints["min"]:
        return False, f"{key} must be at least {constraints['min']}"
    
    if "max" in constraints and value > constraints["max"]:
        return False, f"{key} must be at most {constraints['max']}"
    
    if "choices" in constraints and value not in constraints["choices"]:
        return False, f"{key} must be one of {constraints['choices']}"
    
    return True, None
