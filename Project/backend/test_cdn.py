"""
Test script for CDN service integration.

Run this script to test the CDN service directly and verify URL generation.
"""

from cdn_service import generate_streaming_url, get_cdn_service

def test_cdn_service():
    """Test the CDN service with different regions."""
    print("=" * 60)
    print("Testing Mock CDN Service")
    print("=" * 60)
    
    # Test cases
    test_cases = [
        {"track_id": "test123", "region": "CA", "username": "testuser_ca"},
        {"track_id": "test456", "region": "US", "username": "testuser_us"},
        {"track_id": "test789", "region": "CA", "username": "testuser_ca2"},
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\nTest Case {i}:")
        print(f"  Track ID: {test['track_id']}")
        print(f"  Region: {test['region']}")
        print(f"  Username: {test['username']}")
        
        result = generate_streaming_url(
            track_id=test['track_id'],
            region_code=test['region'],
            username=test['username']
        )
        
        print(f"\n  Generated CDN URL:")
        print(f"  {result['cdn_url']}")
        print(f"\n  CDN Metadata:")
        print(f"    Edge Node: {result['edge_node']}")
        print(f"    Region: {result['region']}")
        print(f"    Format: {result['format']}")
        print(f"    Bitrate: {result['bitrate']}")
        print(f"    Token: {result['token']}")
        print(f"    Expires At: {result['expires_at']}")
    
    # Test edge node selection consistency
    print("\n" + "=" * 60)
    print("Testing Edge Node Selection Consistency")
    print("=" * 60)
    
    # Same track and region should route to same edge node
    result1 = generate_streaming_url("consistent123", "CA", "user1")
    result2 = generate_streaming_url("consistent123", "CA", "user2")
    
    print(f"\nSame track, same region, different users:")
    print(f"  User 1 Edge Node: {result1['edge_node']}")
    print(f"  User 2 Edge Node: {result2['edge_node']}")
    print(f"  Consistent: {result1['edge_node'] == result2['edge_node']}")
    
    # Different regions should route to different edge nodes
    result_ca = generate_streaming_url("test123", "CA", "user")
    result_us = generate_streaming_url("test123", "US", "user")
    
    print(f"\nSame track, different regions:")
    print(f"  CA Edge Node: {result_ca['edge_node']}")
    print(f"  US Edge Node: {result_us['edge_node']}")
    print(f"  Different: {result_ca['edge_node'] != result_us['edge_node']}")
    
    print("\n" + "=" * 60)
    print("CDN Service Test Complete!")
    print("=" * 60)

if __name__ == "__main__":
    test_cdn_service()

