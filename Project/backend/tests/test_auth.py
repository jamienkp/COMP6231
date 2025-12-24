"""
Tests for authentication endpoints and utilities.
"""
import pytest
from fastapi import HTTPException
from unittest.mock import patch, MagicMock
from auth import hash_password, verify_password, create_access_token, get_current_user
from schemas import User


@pytest.mark.unit
@pytest.mark.auth
class TestPasswordHashing:
    """Test password hashing functions."""
    
    def test_hash_password(self):
        """Test password hashing."""
        password = "testpassword123"
        hashed = hash_password(password)
        assert hashed != password
        assert len(hashed) > 0
    
    def test_verify_password_correct(self):
        """Test password verification with correct password."""
        password = "testpassword123"
        hashed = hash_password(password)
        assert verify_password(password, hashed) is True
    
    def test_verify_password_incorrect(self):
        """Test password verification with incorrect password."""
        password = "testpassword123"
        wrong_password = "wrongpassword"
        hashed = hash_password(password)
        assert verify_password(wrong_password, hashed) is False


@pytest.mark.unit
@pytest.mark.auth
class TestTokenCreation:
    """Test JWT token creation."""
    
    def test_create_access_token(self):
        """Test access token creation."""
        username = "testuser"
        token = create_access_token({"sub": username})
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0


@pytest.mark.unit
@pytest.mark.auth
class TestGetCurrentUser:
    """Test get_current_user dependency."""
    
    @patch('auth.run_query')
    @patch('auth.jwt.decode')
    def test_get_current_user_valid_token(self, mock_decode, mock_run_query):
        """Test getting current user with valid token."""
        # Mock JWT decode
        mock_decode.return_value = {"sub": "testuser"}
        
        # Mock Neo4j query
        mock_run_query.return_value = [{"u": {"username": "testuser", "region": "canada"}}]
        
        # Mock Redis cache
        with patch('auth.get_cached_session', return_value=None):
            with patch('auth.get_cached_user', return_value=None):
                with patch('auth.cache_user_session'):
                    user = get_current_user("valid_token")
                    assert user.username == "testuser"
                    assert user.region == "canada"  # Region comes from DB as-is
    
    @patch('auth.jwt.decode')
    def test_get_current_user_invalid_token(self, mock_decode):
        """Test getting current user with invalid token."""
        from jose import JWTError
        mock_decode.side_effect = JWTError("Invalid token")
        
        with pytest.raises(HTTPException) as exc_info:
            get_current_user("invalid_token")
        assert exc_info.value.status_code == 401
    
    def test_get_current_user_missing_token(self):
        """Test getting current user with missing token."""
        with pytest.raises(HTTPException) as exc_info:
            get_current_user(None)
        assert exc_info.value.status_code == 401
    
    @patch('auth.get_cached_session')
    def test_get_current_user_cached(self, mock_cached_session):
        """Test getting current user from cache."""
        mock_cached_session.return_value = {
            "username": "testuser",
            "user_data": {"username": "testuser", "region": "CA"}
        }
        
        user = get_current_user("cached_token")
        assert user.username == "testuser"
        assert user.region == "CA"

