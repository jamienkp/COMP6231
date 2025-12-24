"""
Script to add AllowedRegions property to tracks in Neo4j.
This sets up region restrictions: some tracks for CA only, some for US only.
"""
from db import run_query

# Query to add AllowedRegions to tracks
# This will randomly assign CA or US to tracks for demo purposes
add_allowed_regions_query = """
MATCH (t:Track)
WHERE t.TrackId IS NOT NULL
WITH t, rand() as random
SET t.AllowedRegions = CASE
    WHEN random < 0.5 THEN "CA"
    WHEN random < 0.75 THEN "US"
    ELSE "CA,US"
END
RETURN count(t) as tracks_updated
"""

# Alternative: Set specific tracks to specific regions
# You can modify this to set specific tracks to CA or US
set_specific_regions_query = """
// Example: Set first 100 tracks to CA only
MATCH (t:Track)
WHERE t.TrackId IS NOT NULL
WITH t LIMIT 100
SET t.AllowedRegions = "CA"
RETURN count(t) as ca_tracks

UNION ALL

// Set next 100 tracks to US only
MATCH (t:Track)
WHERE t.TrackId IS NOT NULL
WITH t SKIP 100 LIMIT 100
SET t.AllowedRegions = "US"
RETURN count(t) as us_tracks

UNION ALL

// Set remaining tracks to both CA and US
MATCH (t:Track)
WHERE t.TrackId IS NOT NULL AND t.AllowedRegions IS NULL
SET t.AllowedRegions = "CA,US"
RETURN count(t) as both_regions_tracks
"""

def setup_region_restrictions():
    """Set up AllowedRegions for tracks."""
    print("Setting up region restrictions for tracks...")
    
    try:
        # Use the random assignment approach
        result = run_query(add_allowed_regions_query)
        
        if result:
            print(f"✓ Successfully updated {result[0].get('tracks_updated', 0)} tracks with AllowedRegions")
            print("\nDistribution:")
            print("  - ~50% tracks: CA only")
            print("  - ~25% tracks: US only")
            print("  - ~25% tracks: CA,US (both)")
        else:
            print("⚠ No tracks were updated")
            
    except Exception as e:
        print(f"✗ Error setting up region restrictions: {e}")
        import traceback
        traceback.print_exc()

def setup_specific_regions():
    """Set up specific region restrictions (first 100 = CA, next 100 = US, rest = both)."""
    print("Setting up specific region restrictions...")
    
    try:
        # First, set CA tracks
        result1 = run_query("""
            MATCH (t:Track)
            WHERE t.TrackId IS NOT NULL
            WITH t LIMIT 100
            SET t.AllowedRegions = "CA"
            RETURN count(t) as count
        """)
        
        # Then, set US tracks
        result2 = run_query("""
            MATCH (t:Track)
            WHERE t.TrackId IS NOT NULL
            WITH t SKIP 100 LIMIT 100
            SET t.AllowedRegions = "US"
            RETURN count(t) as count
        """)
        
        # Finally, set remaining to both
        result3 = run_query("""
            MATCH (t:Track)
            WHERE t.TrackId IS NOT NULL AND t.AllowedRegions IS NULL
            SET t.AllowedRegions = "CA,US"
            RETURN count(t) as count
        """)
        
        ca_count = result1[0].get('count', 0) if result1 else 0
        us_count = result2[0].get('count', 0) if result2 else 0
        both_count = result3[0].get('count', 0) if result3 else 0
        
        print(f"✓ Successfully set up region restrictions:")
        print(f"  - {ca_count} tracks: CA only")
        print(f"  - {us_count} tracks: US only")
        print(f"  - {both_count} tracks: CA,US (both)")
            
    except Exception as e:
        print(f"✗ Error setting up region restrictions: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "specific":
        setup_specific_regions()
    else:
        setup_region_restrictions()
    
    print("\n✓ Region restrictions setup complete!")
    print("\nNote: Tracks will now be restricted based on AllowedRegions property.")
    print("CA users can see all tracks but can only play CA-allowed tracks.")
    print("US users can see all tracks but can only play US-allowed tracks.")

