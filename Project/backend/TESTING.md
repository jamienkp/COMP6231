# Testing Documentation

## Overview

This project includes a comprehensive test suite covering all major components of the streaming service backend.

## Test Coverage

### Unit Tests
- **Authentication** (`test_auth.py`): Password hashing, token creation, user authentication
- **CDN Service** (`test_cdn_service.py`): Edge node selection, URL generation, region routing
- **Redis Client** (`test_redis_client.py`): Caching operations, fault tolerance

### Integration Tests
- **Authentication API** (`test_api_auth.py`): Registration, login endpoints
- **Search API** (`test_api_search.py`): Music search functionality
- **Streaming API** (`test_api_streaming.py`): CDN URL generation, region restrictions
- **Library API** (`test_api_library.py`): Save/remove tracks, get library
- **Top Tracks API** (`test_api_top_tracks.py`): Play history, top tracks
- **Collections API** (`test_api_collections.py`): Genre-based collections

## Quick Start

### Run All Tests
```bash
cd backend
source venv/bin/activate
pytest
```

### Run with Coverage
```bash
pytest --cov=. --cov-report=html
open htmlcov/index.html  # View coverage report
```

### Run Specific Test Categories
```bash
# Unit tests only
pytest -m unit

# Integration tests only
pytest -m integration

# API tests only
pytest -m api

# CDN tests
pytest -m cdn

# Redis tests
pytest -m redis
```

### Run Specific Test File
```bash
pytest tests/test_api_streaming.py -v
```

## Test Structure

```
backend/
├── tests/
│   ├── __init__.py
│   ├── conftest.py              # Shared fixtures
│   ├── test_auth.py             # Auth utilities
│   ├── test_cdn_service.py      # CDN service
│   ├── test_redis_client.py     # Redis client
│   ├── test_api_auth.py         # Auth API
│   ├── test_api_search.py       # Search API
│   ├── test_api_streaming.py    # Streaming API
│   ├── test_api_library.py      # Library API
│   ├── test_api_top_tracks.py   # Top tracks API
│   └── test_api_collections.py  # Collections API
├── pytest.ini                   # Pytest configuration
└── run_tests.sh                 # Test runner script
```

## Test Fixtures

Common fixtures available in `conftest.py`:

- `client`: FastAPI test client
- `mock_user`: Mock user object
- `auth_token`: JWT authentication token
- `auth_headers`: Authorization headers for requests
- `mock_neo4j_query`: Mock Neo4j database queries
- `mock_redis_client`: Mock Redis client
- `sample_track_data`: Sample track data structure
- `sample_search_results`: Sample search results
- `mock_cdn_service`: Mock CDN service

## Mocking Strategy

Tests use extensive mocking to:
- **Avoid database dependencies**: Neo4j queries are mocked
- **Avoid Redis dependencies**: Redis operations are mocked
- **Isolate components**: Each test focuses on specific functionality
- **Fast execution**: Tests run quickly without external services

## Example Test

```python
@pytest.mark.integration
@pytest.mark.api
class TestStreamingEndpoint:
    """Test streaming URL endpoint."""
    
    @patch('main.get_cached_region_restriction')
    @patch('main.generate_streaming_url')
    def test_get_streaming_url_success(
        self, mock_cdn, mock_cached_restriction,
        client, auth_headers
    ):
        """Test successful streaming URL retrieval."""
        mock_cached_restriction.return_value = True
        mock_cdn.return_value = {
            "cdn_url": "https://edge-toronto.streaming-service.com/...",
            "edge_node": "edge-toronto.streaming-service.com",
            "region": "CA",
            "format": "mp3",
            "bitrate": "320kbps",
            "expires_at": 1234567890,
            "token": "abc123"
        }
        
        response = client.get(
            "/stream/test_track_123",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        assert "streaming_url" in response.json()
```

## Continuous Integration

Tests can be integrated into CI/CD pipelines:

```yaml
# GitHub Actions example
- name: Run tests
  run: |
    cd backend
    pip install -r requirements.txt
    pytest --cov=. --cov-report=xml
```

## Test Statistics

- **Total Test Files**: 10
- **Test Categories**: Unit, Integration, API
- **Coverage**: Configurable with pytest-cov
- **Execution Time**: < 5 seconds for full suite

## Troubleshooting

### Import Errors
Ensure you're in the backend directory and virtual environment is activated:
```bash
cd backend
source venv/bin/activate
```

### Missing Dependencies
Install test dependencies:
```bash
pip install -r requirements.txt
```

### Database Connection Errors
Tests use mocking, so no actual database connection is needed. If you see connection errors, check that mocks are properly configured.

## Best Practices

1. **Use appropriate markers**: Mark tests as `unit`, `integration`, or `api`
2. **Mock external dependencies**: Don't rely on actual database/Redis connections
3. **Test edge cases**: Include tests for error conditions
4. **Keep tests isolated**: Each test should be independent
5. **Use descriptive names**: Test names should clearly describe what they test

## Future Enhancements

Potential additions to the test suite:
- Performance/load tests
- End-to-end tests
- Frontend component tests
- Database integration tests (optional)
- Redis integration tests (optional)

