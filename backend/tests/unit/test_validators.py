"""Tests for validation utilities."""

import pytest

from app.utils.validators import (
    sanitize_input,
    validate_email,
    validate_password_strength,
    validate_tweet_content,
    validate_username,
)


class TestEmailValidation:
    """Test email validation."""

    def test_valid_email(self):
        """Test valid email addresses."""
        assert validate_email("user@example.com")
        assert validate_email("test.user@example.co.uk")
        assert validate_email("user+tag@example.com")

    def test_invalid_email(self):
        """Test invalid email addresses."""
        assert not validate_email("invalid")
        assert not validate_email("@example.com")
        assert not validate_email("user@")
        assert not validate_email("user @example.com")


class TestUsernameValidation:
    """Test username validation."""

    def test_valid_username(self):
        """Test valid usernames."""
        assert validate_username("user123")
        assert validate_username("test_user")
        assert validate_username("user-name")

    def test_invalid_username(self):
        """Test invalid usernames."""
        assert not validate_username("ab")  # Too short
        assert not validate_username("a" * 51)  # Too long
        assert not validate_username("user@name")  # Invalid character
        assert not validate_username("user name")  # Space


class TestPasswordValidation:
    """Test password strength validation."""

    def test_strong_password(self):
        """Test strong password."""
        is_valid, errors = validate_password_strength("StrongPass123!")
        assert is_valid
        assert len(errors) == 0

    def test_weak_password_too_short(self):
        """Test password too short."""
        is_valid, errors = validate_password_strength("Short1!")
        assert not is_valid
        assert "at least 12 characters" in errors[0]

    def test_weak_password_no_uppercase(self):
        """Test password without uppercase."""
        is_valid, errors = validate_password_strength("weakpassword123!")
        assert not is_valid
        assert any("uppercase" in error for error in errors)

    def test_weak_password_no_digit(self):
        """Test password without digit."""
        is_valid, errors = validate_password_strength("WeakPassword!")
        assert not is_valid
        assert any("digit" in error for error in errors)

    def test_weak_password_no_special(self):
        """Test password without special character."""
        is_valid, errors = validate_password_strength("WeakPassword123")
        assert not is_valid
        assert any("special character" in error for error in errors)


class TestInputSanitization:
    """Test input sanitization."""

    def test_sanitize_whitespace(self):
        """Test whitespace trimming."""
        assert sanitize_input("  test  ") == "test"
        assert sanitize_input("\ntest\n") == "test"

    def test_sanitize_null_bytes(self):
        """Test null byte removal."""
        assert sanitize_input("test\x00data") == "testdata"

    def test_sanitize_length_limit(self):
        """Test length limiting."""
        long_string = "a" * 2000
        result = sanitize_input(long_string, max_length=100)
        assert len(result) == 100


class TestTweetValidation:
    """Test tweet content validation."""

    def test_valid_tweet(self):
        """Test valid tweet content."""
        is_valid, error = validate_tweet_content("This is a valid tweet.")
        assert is_valid
        assert error is None

    def test_empty_tweet(self):
        """Test empty tweet."""
        is_valid, error = validate_tweet_content("")
        assert not is_valid
        assert "cannot be empty" in error

    def test_tweet_too_long(self):
        """Test tweet exceeding character limit."""
        long_tweet = "a" * 281
        is_valid, error = validate_tweet_content(long_tweet)
        assert not is_valid
        assert "exceeds 280 characters" in error
