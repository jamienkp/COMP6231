"""
Pytest configuration and fixtures for testing.
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch, MagicMock
import os
from typing import Generator

# Set test environment variables
os.environ["NEO4J_URI"] = os.getenv("NEO4J_URI", "neo4j://localhost:7687")
os.environ["NEO4J_USER"] = os.getenv("NEO4J_USER", "neo4j")
os.environ["NEO4J_PASSWORD"] = os.getenv("NEO4J_PASSWORD", "password")
os.environ["REDIS_HOST"] = os.getenv("REDIS_HOST", "localhost")
os.environ["REDIS_PORT"] = os.getenv("REDIS_PORT", "6379")
os.environ["SECRET_KEY"] = "test-secret-key-for-testing-only"
os.environ["ALGORITHM"] = "HS256"

from main import app
from auth import create_access_token
from schemas import User


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """Create a test client for the FastAPI app."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def mock_user() -> User:
    """Create a mock user for testing."""
    return User(username="testuser", region="CA")


@pytest.fixture
def auth_token(mock_user: User) -> str:
    """Generate an authentication token for testing."""
    return create_access_token({"sub": mock_user.username})


@pytest.fixture
def auth_headers(auth_token: str) -> dict:
    """Create authorization headers for authenticated requests."""
    return {"Authorization": f"Bearer {auth_token}"}


@pytest.fixture
def mock_neo4j_query():
    """Mock Neo4j query execution."""
    with patch('db.run_query') as mock:
        yield mock


@pytest.fixture
def mock_redis_client():
    """Mock Redis client."""
    with patch('redis_client.get_redis_client') as mock:
        mock_redis = MagicMock()
        mock.return_value = mock_redis
        yield mock_redis


@pytest.fixture
def sample_track_data():
    """Sample track data for testing."""
    return {
        "track_id": "test_track_123",
        "track_name": "Test Track",
        "artist_name": "Test Artist",
        "album_name": "Test Album",
        "track_preview_url": "https://example.com/preview.mp3",
        "track_is_playable": "True",
        "album_id": "test_album_123",
        "artist_id": "test_artist_123",
        "allowed_regions": "CA,US"
    }


@pytest.fixture
def sample_search_results():
    """Sample search results for testing."""
    return [
        {
            "type": "track",
            "id": "track1",
            "name": "Test Track 1",
            "preview": "https://example.com/preview1.mp3",
            "album_id": "album1",
            "artist_id": "artist1",
            "album_cover_url": "https://example.com/cover1.jpg",
            "artist_cover_url": "https://example.com/artist1.jpg",
            "album_name": "Test Album 1",
            "artist_name": "Test Artist 1"
        },
        {
            "type": "track",
            "id": "track2",
            "name": "Test Track 2",
            "preview": "https://example.com/preview2.mp3",
            "album_id": "album2",
            "artist_id": "artist2",
            "album_cover_url": "https://example.com/cover2.jpg",
            "artist_cover_url": "https://example.com/artist2.jpg",
            "album_name": "Test Album 2",
            "artist_name": "Test Artist 2"
        }
    ]


@pytest.fixture
def mock_cdn_service():
    """Mock CDN service."""
    with patch('cdn_service.generate_streaming_url') as mock:
        mock.return_value = {
            "cdn_url": "https://edge-toronto.streaming-service.com/v1/stream/ca/test_track_123.mp3?token=abc123",
            "edge_node": "edge-toronto.streaming-service.com",
            "region": "CA",
            "format": "mp3",
            "bitrate": "320kbps",
            "expires_at": 1234567890,
            "token": "abc123"
        }
        yield mock

