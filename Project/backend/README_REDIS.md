# Redis Distributed Key-Value Store Integration

This document describes the Redis integration for caching user sessions, region restrictions, and music metadata.

## Overview

Redis is used as a distributed key-value store to:
- **Cache user sessions** - Reduce database queries for authentication
- **Cache region restrictions** - Speed up region-based access checks
- **Cache music metadata** - Improve search and track retrieval performance
- **Cache search results** - Reduce Neo4j query load
- **Cache collections** - Speed up genre-based track listings

## Features

### Fault-Tolerant Design
- **Graceful degradation**: If Redis is unavailable, the system continues to work without caching
- **Automatic reconnection**: Redis client attempts to reconnect on connection failures
- **Error handling**: All Redis operations are wrapped in try-catch blocks

### Cache Types

1. **User Sessions** (`session:{token}`)
   - TTL: 24 hours
   - Stores: username, region, token

2. **User Data** (`user:{username}`)
   - TTL: 1 hour
   - Stores: username, region

3. **Track Metadata** (`track:{track_id}`)
   - TTL: 6 hours
   - Stores: track information (name, artist, album, etc.)

4. **Region Restrictions** (`region_restriction:{track_id}:{region}`)
   - TTL: 12 hours
   - Stores: whether a track is allowed in a region

5. **Search Results** (`search:{query}:{region}`)
   - TTL: 5 minutes
   - Stores: search result arrays

6. **Collections** (`collection:{genre}:{limit}`)
   - TTL: 30 minutes
   - Stores: genre-based track collections

## Configuration

### Environment Variables

```bash
REDIS_HOST=localhost          # Redis server host
REDIS_PORT=6379              # Redis server port
REDIS_PASSWORD=              # Redis password (optional)
REDIS_DB=0                   # Redis database number
REDIS_SOCKET_TIMEOUT=5       # Socket timeout in seconds
REDIS_SOCKET_CONNECT_TIMEOUT=5  # Connection timeout in seconds
```

### Default Configuration

If environment variables are not set, the system uses:
- Host: `localhost`
- Port: `6379`
- No password
- Database: `0`

## Installation

1. Install Redis (if not already installed):

```bash
# macOS
brew install redis

# Ubuntu/Debian
sudo apt-get install redis-server

# Docker
docker run -d -p 6379:6379 redis:latest
```

2. Install Python dependencies:

```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

3. Start Redis:

```bash
# macOS (Homebrew)
brew services start redis

# Linux
sudo systemctl start redis

# Or run directly
redis-server
```

## Usage

### Automatic Caching

The system automatically caches data when:
- User logs in → Session cached
- User authenticates → Session/user data checked from cache
- Track metadata fetched → Cached for future requests
- Region restrictions checked → Cached to avoid repeated checks
- Search performed → Results cached
- Collections fetched → Results cached

### Manual Cache Management

#### Check Cache Statistics

```bash
GET /cache/stats
```

Response:
```json
{
  "cache_available": true,
  "statistics": {
    "available": true,
    "connected_clients": 1,
    "used_memory_human": "1.2M",
    "keyspace_hits": 150,
    "keyspace_misses": 10,
    "total_keys": 45
  }
}
```

#### Invalidate All Cache

```bash
DELETE /cache/invalidate
```

**Warning**: This clears all cached data. Use with caution.

## API Integration

### Authentication (`auth.py`)

- **`get_current_user()`**: Checks Redis cache first before querying Neo4j
- **Cache hit**: Returns immediately without database query
- **Cache miss**: Queries Neo4j, then caches result

### Search Endpoint (`/search`)

- Checks cache for search results
- Returns cached results if available
- Caches new results after querying Neo4j

### Collections Endpoint (`/collections/{genre}`)

- Checks cache for genre collections
- Returns cached results if available
- Caches new results after querying Neo4j

### Streaming Endpoint (`/stream/{track_id}`)

- Checks cache for track metadata
- Checks cache for region restrictions
- Caches both metadata and restrictions

## Monitoring

### Cache Hit Rate

Monitor cache effectiveness using `/cache/stats`:
- `keyspace_hits`: Number of successful cache lookups
- `keyspace_misses`: Number of cache misses
- Hit rate = `keyspace_hits / (keyspace_hits + keyspace_misses)`

### Memory Usage

Monitor Redis memory usage:
- `used_memory_human`: Human-readable memory usage
- Set `maxmemory` in Redis config to prevent memory issues

## Scalability

### Multi-Node Deployment

For distributed deployments:

1. **Redis Cluster**: Use Redis Cluster for high availability
2. **Redis Sentinel**: Use Sentinel for automatic failover
3. **Load Balancing**: Multiple backend instances can share the same Redis instance

### Performance Benefits

- **Reduced Database Load**: Cached queries don't hit Neo4j
- **Faster Response Times**: Cache lookups are sub-millisecond
- **Better Scalability**: Can handle more concurrent users

## Troubleshooting

### Redis Not Available

If Redis is unavailable:
- System continues to work (fault-tolerant)
- All requests go directly to Neo4j
- No caching occurs
- Check logs for connection errors

### Connection Issues

1. Check Redis is running:
```bash
redis-cli ping
# Should return: PONG
```

2. Check connection settings:
```bash
# Test connection
redis-cli -h localhost -p 6379 ping
```

3. Check firewall/network:
```bash
# Test port accessibility
telnet localhost 6379
```

### Cache Not Working

1. Verify Redis is available:
```bash
GET /cache/stats
```

2. Check cache keys:
```bash
redis-cli
> KEYS *
```

3. Check TTL on keys:
```bash
redis-cli
> TTL session:your_token_here
```

## Best Practices

1. **TTL Selection**: Choose appropriate TTLs based on data freshness requirements
2. **Cache Invalidation**: Invalidate cache when data changes
3. **Memory Management**: Monitor Redis memory usage
4. **Error Handling**: Always handle Redis failures gracefully
5. **Monitoring**: Regularly check cache hit rates

## Future Enhancements

- [ ] Redis Cluster support for high availability
- [ ] Cache warming strategies
- [ ] Advanced cache invalidation patterns
- [ ] Metrics and alerting integration
- [ ] Cache compression for large objects

