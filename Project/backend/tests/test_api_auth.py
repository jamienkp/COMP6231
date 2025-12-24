"""
Tests for authentication API endpoints.
"""
import pytest
from unittest.mock import patch, MagicMock


@pytest.mark.integration
@pytest.mark.api
class TestRegisterEndpoint:
    """Test user registration endpoint."""
    
    @patch('main.run_query')
    def test_register_success(self, mock_query, client):
        """Test successful user registration."""
        # First call checks if user exists (returns None)
        # Second call creates the user
        mock_query.side_effect = [None, [{"result": "created"}]]
        
        response = client.post(
            "/register",
            data={
                "username": "newuser",
                "password": "password123",
                "region": "CA"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "User registered successfully"
        assert data["user"] == "newuser"
        assert data["region"] == "CA"
    
    def test_register_duplicate_username(self, client, mock_neo4j_query):
        """Test registration with duplicate username."""
        mock_neo4j_query.return_value = [{"u": {"username": "existinguser"}}]
        
        response = client.post(
            "/register",
            data={
                "username": "existinguser",
                "password": "password123",
                "region": "CA"
            }
        )
        
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]
    
    def test_register_missing_fields(self, client):
        """Test registration with missing fields."""
        response = client.post(
            "/register",
            data={
                "username": "newuser"
                # Missing password and region
            }
        )
        
        assert response.status_code == 422  # Validation error


@pytest.mark.integration
@pytest.mark.api
class TestLoginEndpoint:
    """Test user login endpoint."""
    
    @patch('main.run_query')
    @patch('main.ver_pass')
    @patch('main.create_access_token')
    @patch('main.cache_user_session')
    def test_login_success(self, mock_cache, mock_token, mock_verify, mock_query, client):
        """Test successful login."""
        mock_query.return_value = [{"u": {"username": "testuser", "password": "hashed", "region": "CA"}}]
        mock_verify.return_value = True
        mock_token.return_value = "test_token_123"
        
        response = client.post(
            "/login",
            data={
                "username": "testuser",
                "password": "password123"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        # Verify create_access_token was called with a dict
        mock_token.assert_called_once()
        call_args = mock_token.call_args[0][0]
        assert isinstance(call_args, dict)
        assert "sub" in call_args
    
    @patch('main.run_query')
    @patch('main.ver_pass')
    def test_login_invalid_credentials(self, mock_verify, mock_query, client):
        """Test login with invalid credentials."""
        mock_query.return_value = [{"u": {"username": "testuser", "password": "hashed", "region": "CA"}}]
        mock_verify.return_value = False
        
        response = client.post(
            "/login",
            data={
                "username": "testuser",
                "password": "wrongpassword"
            }
        )
        
        assert response.status_code == 400  # main.py returns 400, not 401
        assert "Invalid" in response.json()["detail"]
    
    @patch('main.run_query')
    def test_login_user_not_found(self, mock_query, client):
        """Test login with non-existent user."""
        mock_query.return_value = None
        
        response = client.post(
            "/login",
            data={
                "username": "nonexistent",
                "password": "password123"
            }
        )
        
        assert response.status_code == 400  # main.py returns 400, not 401

