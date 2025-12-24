user_return_query = """
        MATCH (u:User {username: $username})
        RETURN u
    """

user_create_query = """
        CREATE (u:User {
            username: $username,
            password: $password,
            region: $region
        })
        RETURN u
    """

user_region_update_query = """
        MATCH (u:User {username: $username})
        SET u.region = $region
        RETURN u
    """


# -----------------------------
# SEARCH MUSIC (Track / Artist / Album)
# -----------------------------

search_music_query = """
    // Search tracks by name, artist name, or album name
    // Handles both flat structure (props on Track) and relational structure (separate nodes)
    MATCH (t:Track)-[]-(ar:Artist)-[]-(al:Album)
    WHERE (t.TrackName IS NOT NULL AND toLower(t.TrackName) CONTAINS toLower($q))
       OR (t.ArtistName IS NOT NULL AND toLower(t.ArtistName) CONTAINS toLower($q))
       OR (t.AlbumName IS NOT NULL AND toLower(t.AlbumName) CONTAINS toLower($q))
       OR EXISTS {
           // Search via Artist relationship (Artist has 'name' property) - matches user's query pattern
           MATCH (a:Artist)-[]-(t)
           WHERE toLower(a.name) CONTAINS toLower($q)
              OR (a.ArtistName IS NOT NULL AND toLower(a.ArtistName) CONTAINS toLower($q))
       }
       OR EXISTS {
           // Search via Album relationship
           MATCH (al:Album)-[]-(t)
           WHERE toLower(al.AlbumName) CONTAINS toLower($q)
              OR (al.name IS NOT NULL AND toLower(al.name) CONTAINS toLower($q))
       }
       OR EXISTS {
           // Search via AlbumId property match
           MATCH (al:Album {AlbumId: t.TrackAlbumId})
           WHERE toLower(al.AlbumName) CONTAINS toLower($q)
       }
       OR EXISTS {
           // Search via ArtistId property match
           MATCH (a:Artist {ArtistId: t.ArtistId})
           WHERE toLower(a.name) CONTAINS toLower($q)
              OR (a.ArtistName IS NOT NULL AND toLower(a.ArtistName) CONTAINS toLower($q))
       }
    RETURN {
        type: coalesce(t.TrackType, ar.ArtistType, al.AlbumType, ""),
        id: coalesce(t.TrackId, ""),
        name: coalesce(t.TrackName, ""),
        preview: coalesce(t.TrackPreviewUrl, null),
        album_id: coalesce(t.TrackAlbumId, ""),
        artist_id: coalesce(ar.ArtistId, ""),
        album_cover_url: coalesce(t.AlbumCoverUrl, al.AlbumCoverUrl, null),
        artist_cover_url: coalesce(t.ArtistCoverUrl, ar.ArtistCoverUrl, null),
        album_name: coalesce(t.AlbumName, al.AlbumName, ""),
        artist_name: coalesce(t.ArtistName, ar.name, ar.ArtistName, "")
    } AS result
    LIMIT 20;
"""


# -----------------------------
# TOP TRACKS (User Listening History)
# -----------------------------

# Query to get top tracks for a user
top_tracks_query = """
    MATCH (u:User {username: $username})-[r:LISTENED_TO]->(t:Track)
    // Get artist via relationship (PERFORMED) or via ArtistId property
    OPTIONAL MATCH (a_rel:Artist)-[]-(t)
    OPTIONAL MATCH (a_prop:Artist {ArtistId: t.ArtistId})
    // Get album via relationship or via AlbumId property
    OPTIONAL MATCH (al_rel:Album)-[]-(t)
    OPTIONAL MATCH (al_prop:Album {AlbumId: t.TrackAlbumId})
    WITH t, r,
         coalesce(a_rel, a_prop) as a,
         coalesce(al_rel, al_prop) as al
    RETURN {
        type: "track",
        id: coalesce(t.TrackId, ""),
        name: coalesce(t.TrackName, ""),
        preview: coalesce(t.TrackPreviewUrl, null),
        album_id: coalesce(t.TrackAlbumId, ""),
        artist_id: coalesce(a.ArtistId, ""),
        album_cover_url: coalesce(t.AlbumCoverUrl, al.AlbumCoverUrl, null),
        artist_cover_url: coalesce(t.ArtistCoverUrl, a.ArtistCoverUrl, null),
        album_name: coalesce(t.AlbumName, al.AlbumName, ""),
        artist_name: coalesce(t.ArtistName, a.name, a.ArtistName, ""),
        play_count: coalesce(r.play_count, 0),
        last_played: coalesce(r.last_played, null)
    } AS result
    ORDER BY coalesce(r.play_count, 0) DESC, coalesce(r.last_played, null) DESC
    LIMIT $limit
"""

# Query to record a track play
record_track_play_query = """
    MATCH (u:User {username: $username})
    MATCH (t:Track {TrackId: $track_id})
    MERGE (u)-[r:LISTENED_TO]->(t)
    ON CREATE SET 
        r.play_count = 1,
        r.last_played = datetime()
    ON MATCH SET 
        r.play_count = r.play_count + 1,
        r.last_played = datetime()
    RETURN r
"""


# -----------------------------
# LIBRARY (Saved Tracks)
# -----------------------------

# Query to save a track to user's library
save_track_to_library_query = """
    MATCH (u:User {username: $username})
    MATCH (t:Track {TrackId: $track_id})
    MERGE (u)-[r:SAVED]->(t)
    ON CREATE SET 
        r.saved_at = datetime()
    RETURN r
"""

# Query to remove a track from user's library
remove_track_from_library_query = """
    MATCH (u:User {username: $username})-[r:SAVED]->(t:Track {TrackId: $track_id})
    DELETE r
    RETURN count(r) as deleted
"""

# Query to get all saved tracks for a user
get_library_tracks_query = """
    MATCH (u:User {username: $username})-[r:SAVED]->(t:Track)
    // Get artist via relationship (PERFORMED) - take first one if multiple
    OPTIONAL MATCH (a_rel:Artist)-[]-(t)
    WITH t, r, collect(DISTINCT a_rel)[0] as a_rel_first
    // Get artist via property if relationship didn't find one
    OPTIONAL MATCH (a_prop:Artist {ArtistId: t.ArtistId})
    WITH t, r, coalesce(a_rel_first, a_prop) as a
    // Get album via relationship - take first one if multiple
    OPTIONAL MATCH (al_rel:Album)-[]-(t)
    WITH t, r, a, collect(DISTINCT al_rel)[0] as al_rel_first
    // Get album via property if relationship didn't find one
    OPTIONAL MATCH (al_prop:Album {AlbumId: t.TrackAlbumId})
    WITH DISTINCT t, r, a, coalesce(al_rel_first, al_prop) as al
    RETURN {
        type: "track",
        id: coalesce(t.TrackId, ""),
        name: coalesce(t.TrackName, ""),
        preview: coalesce(t.TrackPreviewUrl, null),
        album_id: coalesce(a.TrackAlbumId, ""),
        artist_id: coalesce(t.ArtistId, ""),
        album_cover_url: coalesce(t.AlbumCoverUrl, al.AlbumCoverUrl, null),
        artist_cover_url: coalesce(t.ArtistCoverUrl, a.ArtistCoverUrl, null),
        album_name: coalesce(t.AlbumName, al.AlbumName, ""),
        artist_name: coalesce(t.ArtistName, a.name, a.ArtistName, ""),
        saved_at: coalesce(r.saved_at, null)
    } AS result
    ORDER BY coalesce(r.saved_at, null) DESC
    LIMIT $limit
"""


# -----------------------------
# COLLECTIONS (Genre-based Collections)
# -----------------------------

# Query to get tracks by genre (via Genre node relationships)
get_tracks_by_genre_query = """
    MATCH (g:Genre)
    WHERE toLower(g.name) = toLower($genre_name)
    MATCH (g)-[]-(t:Track)
    // Get artist via relationship (PERFORMED) - take first one if multiple
    OPTIONAL MATCH (a_rel:Artist)-[]-(t)
    WITH t, collect(DISTINCT a_rel)[0] as a_rel_first
    // Get artist via property if relationship didn't find one
    OPTIONAL MATCH (a_prop:Artist {ArtistId: t.ArtistId})
    WITH t, coalesce(a_rel_first, a_prop) as a
    // Get album via relationship - take first one if multiple
    OPTIONAL MATCH (al_rel:Album)-[]-(t)
    WITH t, a, collect(DISTINCT al_rel)[0] as al_rel_first
    // Get album via property if relationship didn't find one
    OPTIONAL MATCH (al_prop:Album {AlbumId: t.TrackAlbumId})
    WITH DISTINCT t, a, coalesce(al_rel_first, al_prop) as al
    RETURN {
        type: "track",
        id: coalesce(t.TrackId, ""),
        name: coalesce(t.TrackName, ""),
        preview: coalesce(t.TrackPreviewUrl, null),
        album_id: coalesce(t.TrackAlbumId, ""),
        artist_id: coalesce(a.ArtistId, ""),
        album_cover_url: coalesce(t.AlbumCoverUrl, al.AlbumCoverUrl, null),
        artist_cover_url: coalesce(t.ArtistCoverUrl, a.ArtistCoverUrl, null),
        album_name: coalesce(t.AlbumName, al.AlbumName, ""),
        artist_name: coalesce(t.ArtistName, a.name, a.ArtistName, "")
    } AS result
    ORDER BY rand()
    LIMIT $limit
"""

# Query to get tracks by artist genre (via Artist.ArtistGenres property)
get_tracks_by_artist_genre_query = """
    MATCH (a:Artist)
    WHERE a.ArtistGenres IS NOT NULL 
      AND (toLower(a.ArtistGenres) CONTAINS toLower($genre_name)
           OR any(genre in split(a.ArtistGenres, ',') WHERE toLower(trim(genre)) = toLower($genre_name)))
    MATCH (a)-[]-(t:Track)
    // Get album via relationship - take first one if multiple
    OPTIONAL MATCH (al_rel:Album)-[]-(t)
    WITH t, a, collect(DISTINCT al_rel)[0] as al_rel_first
    // Get album via property if relationship didn't find one
    OPTIONAL MATCH (al_prop:Album {AlbumId: t.TrackAlbumId})
    WITH DISTINCT t, a, coalesce(al_rel_first, al_prop) as al
    RETURN {
        type: "track",
        id: coalesce(t.TrackId, ""),
        name: coalesce(t.TrackName, ""),
        preview: coalesce(t.TrackPreviewUrl, null),
        album_id: coalesce(t.TrackAlbumId, ""),
        artist_id: coalesce(ar.ArtistId, ""),
        album_cover_url: coalesce(t.AlbumCoverUrl, al.AlbumCoverUrl, null),
        artist_cover_url: coalesce(t.ArtistCoverUrl, a.ArtistCoverUrl, null),
        album_name: coalesce(t.AlbumName, al.AlbumName, ""),
        artist_name: coalesce(t.ArtistName, a.name, a.ArtistName, "")
    } AS result
    ORDER BY rand()
    LIMIT $limit
"""

# Query to get all available genres
get_available_genres_query = """
    MATCH (g:Genre)
    RETURN g.name as genre_name
    ORDER BY g.name
"""


# -----------------------------
# STREAMING (Region-restricted Track Streaming)
# -----------------------------

# Query to get track metadata for streaming
get_track_for_streaming_query = """
    MATCH (t:Track {TrackId: $track_id})
    // MATCH (t:Track)-[]-(al:Album)
    RETURN {
        track_id: coalesce(t.TrackId, ""),
        track_name: coalesce(t.TrackName, ""),
        artist_name: coalesce(t.ArtistName, t.name, t.ArtistName, ""),
        album_name: coalesce(t.AlbumName, t.AlbumName, ""),
        track_preview_url: coalesce(t.TrackPreviewUrl, null),
        track_is_playable: coalesce(t.TrackIsPlayable, "True"),
        allowed_regions: coalesce(t.AllowedRegions, null),
        album_id: coalesce(t.AlbumId, ""),
        artist_id: coalesce(t.ArtistId, ""),
        track_uri: coalesce(t.TrackUri)
    } AS result
"""


# -----------------------------
# RECENTLY PLAYED (User Listening History - Recent)
# -----------------------------

# Query to get recently played tracks for a user (last 10)
get_recently_played_query = """
    MATCH (u:User {username: $username})-[r:LISTENED_TO]->(t:Track)-[]-(ar:Artist)-[]-(al:Album)
    WHERE r.last_played IS NOT NULL
    RETURN {
        type: "track",
        id: coalesce(t.TrackId, ""),
        name: coalesce(t.TrackName, ""),
        preview: coalesce(t.TrackPreviewUrl, null),
        album_id: coalesce(t.TrackAlbumId, ""),
        artist_id: coalesce(ar.ArtistId, ""),
        album_cover_url: coalesce(al.AlbumCoverUrl, al.AlbumCoverUrl, null),
        artist_cover_url: coalesce(ar.ArtistCoverUrl, null),
        album_name: coalesce(al.AlbumName, ""),
        artist_name: coalesce(t.ArtistName, ar.ArtistName, ""),
        last_played: coalesce(r.last_played, null)
    } AS result
    ORDER BY coalesce(r.last_played, null) DESC
    LIMIT 10
"""
