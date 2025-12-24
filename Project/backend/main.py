from fastapi import FastAPI, HTTPException, Depends, Query, Form, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
from fastapi.responses import FileResponse, StreamingResponse
from schemas import UserCreate, User
from auth import hash_password, verify_password, create_access_token
from db import run_query
from auth import get_current_user
from queries import *
from redis_client import (
    cache_user_session, get_cached_session, get_cached_user, invalidate_user_session,
    cache_track_metadata, get_cached_track_metadata,
    cache_region_restriction, get_cached_region_restriction,
    cache_search_results, get_cached_search_results,
    cache_collection, get_cached_collection,
    get_cache_stats, is_redis_available
)
from cdn_service import generate_streaming_url
import hashlib
import urllib.parse
from datetime import datetime
import os
from pathlib import Path

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = APIKeyHeader(name="Authorization")

@app.post("/register")
def register(username: str = Form(...), password: str = Form(...), region: str = Form(...)):
    #Check user
    exists = run_query(user_return_query, {"username": username})
    if exists:
        raise HTTPException(status_code=400, detail="Username already exists")
    hashed_pw = hashlib.sha256(password.encode()).hexdigest()

    #Create user
    run_query(user_create_query, {
        "username": username,
        "password": hashed_pw,
        "region": region
    })

    return {
        "message": "User registered successfully",
        "user": username,
        "region": region
    }

def ver_pass(pass1: str, pass2: str):
    if pass1 == pass2:
        return True
    else:
        return False


@app.post("/login")
def login(username: str = Form(...), password: str = Form(...)):
    # Fetch user
    result = run_query(user_return_query, {"username": username})

    if not result:
        raise HTTPException(status_code=400, detail="Invalid username or password")

    db_pass = result[0]["u"]["password"]

    if not ver_pass(hashlib.sha256(password.encode()).hexdigest(), db_pass):
        raise HTTPException(status_code=400, detail="Invalid username or password")

    token = create_access_token({"sub": username})

    # Cache user session in Redis
    user_data = {
        "username": username,
        "region": result[0]["u"]["region"]
    }
    cache_user_session(username, token, user_data)

    return {"access_token": token, 
        "token_type": "bearer",
            "message":"Login Successful"
    }


# -----------------------------
# UPDATE REGION
# -----------------------------
@app.patch("/users/{username}/region")
def update_region(username: str, region: str, current_user: User = Depends(get_current_user)):
    # Only same user can update
    if username != current_user.username:
        raise HTTPException(status_code=403, detail="Not allowed")

    # Ensure user exists
    exists = run_query(user_return_query, {"username": username})
    if not exists:
        raise HTTPException(status_code=404, detail="User not found")

    # Update region
    run_query(user_region_update_query, {"username": username, "region": region})

    return {
        "message": "Region updated",
        "new_region": region
    }


# -----------------------------
# SEARCH ENDPOINT
# -----------------------------
@app.get("/search", summary="Search Music")
def search_music(q: str = Query(..., description="Search track names, artists, or albums."), current_user: User = Depends(get_current_user)):
    """
    Search tracks, artists, and albums using a single keyword.
    Returns results filtered by user's region.
    Uses Redis cache for improved performance.
    """
    if not q or q.strip() == "":
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    # Check cache first
    cache_key = f"{q}:{current_user.region}"
    cached_results = get_cached_search_results(cache_key)
    if cached_results is not None:
        return {
            "query": q,
            "count": len(cached_results),
            "results": cached_results,
            "user_region": current_user.region,
            "cached": True
        }

    try:
        results = run_query(search_music_query, {"q": q})
        
        # Extract results safely - handle different response formats
        formatted_results = []
        for r in results:
            if isinstance(r, dict):
                # Check if result is directly in the dict
                if "result" in r:
                    formatted_results.append(r["result"])
                # Or if the entire dict is the result
                elif "type" in r or "id" in r or "name" in r:
                    formatted_results.append(r)
        
        # Cache results
        cache_key = f"{q}:{current_user.region}"
        cache_search_results(cache_key, formatted_results)
        
        return {
            "query": q,
            "count": len(formatted_results),
            "results": formatted_results,
            "user_region": current_user.region,
            "cached": False
        }
    except Exception as e:
        # Log the error for debugging
        import traceback
        error_msg = str(e)
        error_trace = traceback.format_exc()
        print(f"Search error: {error_msg}")
        print(f"Traceback: {error_trace}")
        
        # Check if it's a database/query error
        if "label" in error_msg.lower() or "node" in error_msg.lower() or "property" in error_msg.lower():
            raise HTTPException(
                status_code=503,
                detail="Music database not yet populated. Please wait for data import to complete."
            )
        
        raise HTTPException(
            status_code=500,
            detail=f"Error searching music: {error_msg}"
        )


# -----------------------------
# TOP TRACKS ENDPOINT
# -----------------------------
@app.get("/top-tracks", summary="Get User's Top Tracks")
def get_top_tracks(
    limit: int = Query(10, ge=1, le=50, description="Number of tracks to return"),
    current_user: User = Depends(get_current_user)
):
    """
    Returns the top tracks that the current user has listened to,
    ordered by play count and most recent.
    """
    try:
        results = run_query(top_tracks_query, {
            "username": current_user.username,
            "limit": limit
        })
        
        # Handle None or empty results
        if not results:
            return {
                "count": 0,
                "results": [],
                "user": current_user.username
            }
        
        # Extract results safely
        formatted_results = []
        for r in results:
            if isinstance(r, dict):
                result_item = None
                # Check if result is directly in the dict
                if "result" in r:
                    result_item = r["result"]
                # Or if the entire dict is the result
                elif "type" in r or "id" in r or "name" in r:
                    result_item = r
                
                # Convert datetime objects to strings for JSON serialization
                if result_item and isinstance(result_item, dict):
                    if "last_played" in result_item and result_item["last_played"] is not None:
                        if hasattr(result_item["last_played"], "isoformat"):
                            result_item["last_played"] = result_item["last_played"].isoformat()
                    formatted_results.append(result_item)
        
        return {
            "count": len(formatted_results),
            "results": formatted_results,
            "user": current_user.username
        }
    except Exception as e:
        import traceback
        error_msg = str(e)
        error_trace = traceback.format_exc()
        print(f"Top tracks error: {error_msg}")
        print(f"Traceback: {error_trace}")
        
        if "label" in error_msg.lower() or "node" in error_msg.lower():
            raise HTTPException(
                status_code=503,
                detail="Music database not yet populated. Please wait for data import to complete."
            )
        
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching top tracks: {error_msg}"
        )


# -----------------------------
# RECORD TRACK PLAY ENDPOINT
# -----------------------------
@app.post("/tracks/{track_id}/play", summary="Record Track Play")
# def record_track_play(
#     track_id: str,
#     current_user: User = Depends(get_current_user)
# ):
#     """
#     Records that the current user has played a track.
#     Increments play count and updates last played timestamp.
#     """
#     try:
#         # First, verify the track exists
#         track_check = run_query(
#             "MATCH (t:Track {TrackId: $track_id}) RETURN t.TrackId, t.TrackName LIMIT 1",
#             {"track_id": track_id}
#         )
        
#         if not track_check:
#             raise HTTPException(
#                 status_code=404,
#                 detail=f"Track with ID '{track_id}' not found"
#             )
        
#         # Record the play
#         result = run_query(record_track_play_query, {
#             "username": current_user.username,
#             "track_id": track_id
#         })
        
#         # Get the updated play count
#         play_info = run_query(
#             "MATCH (u:User {username: $username})-[r:LISTENED_TO]->(t:Track {TrackId: $track_id}) RETURN r.play_count as play_count, r.last_played as last_played",
#             {
#                 "username": current_user.username,
#                 "track_id": track_id
#             }
#         )
        
#         play_count = play_info[0]["play_count"] if play_info else 1
        
#         return {
#             "message": "Track play recorded",
#             "track_id": track_id,
#             "track_name": track_check[0].get("t.TrackName", "Unknown"),
#             "user": current_user.username,
#             "play_count": play_count
#         }
#     except HTTPException:
#         raise
#     except Exception as e:
#         import traceback
#         error_msg = str(e)
#         error_trace = traceback.format_exc()
#         print(f"Record play error: {error_msg}")
#         print(f"Traceback: {error_trace}")
        
#         raise HTTPException(
#             status_code=500,
#             detail=f"Error recording track play: {error_msg}"
#         )

# @app.post("/tracks/{track_id}/play", summary="Record Track Play")
def record_track_play(
    track_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Records that the current user has played a track.
    Uses single atomic Cypher query with timeout for optimal performance.
    """
    try:
        # Single atomic query: verify track, record play, return data
        result = run_query("""
            MATCH (u:User {username: $username})
            MATCH (t:Track {TrackId: $track_id})
            MERGE (u)-[r:LISTENED_TO]->(t)
            ON CREATE SET 
                r.play_count = 1, 
                r.last_played = datetime()
            ON MATCH SET 
                r.play_count = coalesce(r.play_count, 0) + 1, 
                r.last_played = datetime()
            RETURN 
                t.TrackId, 
                t.TrackName, 
                r.play_count, 
                r.last_played
            """, {
            "username": current_user.username,
            "track_id": track_id
        }, timeout=20.0)  # Add explicit 10s timeout
        
        if not result:
            raise HTTPException(
                status_code=404,
                detail=f"Track with ID '{track_id}' not found"
            )
        
        # Extract data from single result
        play_data = result[0]
        track_name = play_data.get("t.TrackName", "Unknown")
        play_count = play_data.get("r.play_count", 1)
        last_played = play_data.get("r.last_played")
        
        # Convert datetime to ISO string for JSON
        if last_played and hasattr(last_played, "isoformat"):
            last_played = last_played.isoformat()
        
        return {
            "message": "Track play recorded successfully",
            "track_id": track_id,
            "track_name": track_name,
            "user": current_user.username,
            "play_count": play_count,
            "last_played": last_played
        }
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_msg = str(e)
        print(f"Record play error: {error_msg}")
        print(f"Traceback: {traceback.format_exc()}")
        
        raise HTTPException(
            status_code=500,
            detail="Error recording track play"
        )


# -----------------------------
# LIBRARY ENDPOINTS (Saved Tracks)
# -----------------------------

@app.post("/library/tracks/{track_id}", summary="Save Track to Library")
def save_track_to_library(
    track_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Saves a track to the current user's library.
    """
    try:
        # First, verify the track exists
        track_check = run_query(
            "MATCH (t:Track {TrackId: $track_id}) RETURN t.TrackId, t.TrackName LIMIT 1",
            {"track_id": track_id}
        )
        
        if not track_check:
            raise HTTPException(
                status_code=404,
                detail=f"Track with ID '{track_id}' not found"
            )
        
        # Save the track
        result = run_query(save_track_to_library_query, {
            "username": current_user.username,
            "track_id": track_id
        })
        
        return {
            "message": "Track saved to library",
            "track_id": track_id,
            "track_name": track_check[0].get("t.TrackName", "Unknown"),
            "user": current_user.username
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_msg = str(e)
        error_trace = traceback.format_exc()
        print(f"Save track error: {error_msg}")
        print(f"Traceback: {error_trace}")
        
        raise HTTPException(
            status_code=500,
            detail=f"Error saving track to library: {error_msg}"
        )


@app.delete("/library/tracks/{track_id}", summary="Remove Track from Library")
def remove_track_from_library(
    track_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Removes a track from the current user's library.
    """
    try:
        # Remove the track from library
        result = run_query(remove_track_from_library_query, {
            "username": current_user.username,
            "track_id": track_id
        })
        
        deleted_count = result[0]["deleted"] if result else 0
        
        if deleted_count == 0:
            raise HTTPException(
                status_code=404,
                detail=f"Track with ID '{track_id}' not found in your library"
            )
        
        return {
            "message": "Track removed from library",
            "track_id": track_id,
            "user": current_user.username
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_msg = str(e)
        error_trace = traceback.format_exc()
        print(f"Remove track error: {error_msg}")
        print(f"Traceback: {error_trace}")
        
        raise HTTPException(
            status_code=500,
            detail=f"Error removing track from library: {error_msg}"
        )


@app.get("/library", summary="Get User's Library (Saved Tracks)")
def get_library(
    limit: int = Query(50, ge=1, le=100, description="Number of tracks to return"),
    current_user: User = Depends(get_current_user)
):
    """
    Returns all tracks saved by the current user in their library.
    """
    try:
        results = run_query(get_library_tracks_query, {
            "username": current_user.username,
            "limit": limit
        })
        
        # Handle None or empty results
        if not results:
            return {
                "count": 0,
                "results": [],
                "user": current_user.username
            }
        
        # Extract results safely
        formatted_results = []
        for r in results:
            if isinstance(r, dict):
                result_item = None
                # Check if result is directly in the dict
                if "result" in r:
                    result_item = r["result"]
                # Or if the entire dict is the result
                elif "type" in r or "id" in r or "name" in r:
                    result_item = r
                
                # Convert datetime objects to strings for JSON serialization
                if result_item and isinstance(result_item, dict):
                    if "saved_at" in result_item and result_item["saved_at"] is not None:
                        if hasattr(result_item["saved_at"], "isoformat"):
                            result_item["saved_at"] = result_item["saved_at"].isoformat()
                    formatted_results.append(result_item)
        
        return {
            "count": len(formatted_results),
            "results": formatted_results,
            "user": current_user.username
        }
    except Exception as e:
        import traceback
        error_msg = str(e)
        error_trace = traceback.format_exc()
        print(f"Get library error: {error_msg}")
        print(f"Traceback: {error_trace}")
        
        if "label" in error_msg.lower() or "node" in error_msg.lower():
            raise HTTPException(
                status_code=503,
                detail="Music database not yet populated. Please wait for data import to complete."
            )
        
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching library: {error_msg}"
        )


# -----------------------------
# COLLECTIONS ENDPOINTS (Genre-based Collections)
# -----------------------------

@app.get("/collections", summary="Get Available Collections (Genres)")
def get_available_collections(
    current_user: User = Depends(get_current_user)
):
    """
    Returns a list of available genre collections.
    """
    try:
        genres = run_query(get_available_genres_query)
        
        genre_list = [g.get("genre_name", "") for g in genres if g.get("genre_name")]
        
        return {
            "count": len(genre_list),
            "genres": genre_list
        }
    except Exception as e:
        import traceback
        error_msg = str(e)
        error_trace = traceback.format_exc()
        print(f"Get collections error: {error_msg}")
        print(f"Traceback: {error_trace}")
        
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching collections: {error_msg}"
        )


@app.get("/collections/{genre}", summary="Get Collection by Genre")
def get_collection_by_genre(
    genre: str,
    limit: int = Query(20, ge=1, le=50, description="Number of tracks to return"),
    current_user: User = Depends(get_current_user)
):
    """
    Returns a collection of tracks for a specific genre.
    Tracks are randomly selected from the genre.
    Uses Redis cache for improved performance.
    """
    try:
        # Decode URL-encoded genre (handles %20 for spaces, etc.)
        import urllib.parse
        genre = urllib.parse.unquote(genre)
        
        # Check cache first
        cache_key = f"{genre}:{limit}"
        cached_results = get_cached_collection(cache_key)
        if cached_results is not None:
            return {
                "genre": genre,
                "count": len(cached_results),
                "results": cached_results,
                "cached": True
            }
        
        # First try to get tracks via Genre node relationships
        results = run_query(get_tracks_by_genre_query, {
            "genre_name": genre,
            "limit": limit
        })
        
        # If no results from Genre nodes, try artist genres
        if not results:
            results = run_query(get_tracks_by_artist_genre_query, {
                "genre_name": genre,
                "limit": limit
            })
        
        # Handle None or empty results
        if not results:
            return {
                "genre": genre,
                "count": 0,
                "results": [],
                "message": f"No tracks found for genre '{genre}'"
            }
        
        # Extract results safely
        formatted_results = []
        for r in results:
            if isinstance(r, dict):
                result_item = None
                # Check if result is directly in the dict
                if "result" in r:
                    result_item = r["result"]
                # Or if the entire dict is the result
                elif "type" in r or "id" in r or "name" in r:
                    result_item = r
                
                if result_item and isinstance(result_item, dict):
                    formatted_results.append(result_item)
        
        # Cache results
        cache_key = f"{genre}:{limit}"
        cache_collection(cache_key, formatted_results)
        
        return {
            "genre": genre,
            "count": len(formatted_results),
            "results": formatted_results,
            "cached": False
        }
    except Exception as e:
        import traceback
        error_msg = str(e)
        error_trace = traceback.format_exc()
        print(f"Get collection error: {error_msg}")
        print(f"Traceback: {error_trace}")
        
        if "label" in error_msg.lower() or "node" in error_msg.lower():
            raise HTTPException(
                status_code=503,
                detail="Music database not yet populated. Please wait for data import to complete."
            )
        
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching collection: {error_msg}"
        )


# -----------------------------
# RECENTLY PLAYED ENDPOINT
# -----------------------------

@app.get("/recently-played", summary="Get User's Recently Played Tracks")
def get_recently_played(
    current_user: User = Depends(get_current_user)
):
    """
    Returns the last 10 tracks that the current user has listened to,
    ordered by most recently played.
    """
    try:
        results = run_query(get_recently_played_query, {
            "username": current_user.username
        })
        
        # Handle None or empty results
        if not results:
            return {
                "count": 0,
                "results": [],
                "user": current_user.username
            }
        
        # Extract results safely
        formatted_results = []
        for r in results:
            if isinstance(r, dict):
                result_item = None
                # Check if result is directly in the dict
                if "result" in r:
                    result_item = r["result"]
                # Or if the entire dict is the result
                elif "type" in r or "id" in r or "name" in r:
                    result_item = r
                
                # Convert datetime objects to strings for JSON serialization
                if result_item and isinstance(result_item, dict):
                    if "last_played" in result_item and result_item["last_played"] is not None:
                        if hasattr(result_item["last_played"], "isoformat"):
                            result_item["last_played"] = result_item["last_played"].isoformat()
                    formatted_results.append(result_item)
        
        return {
            "count": len(formatted_results),
            "results": formatted_results,
            "user": current_user.username
        }
    except Exception as e:
        import traceback
        error_msg = str(e)
        error_trace = traceback.format_exc()
        print(f"Recently played error: {error_msg}")
        print(f"Traceback: {error_trace}")
        
        if "label" in error_msg.lower() or "node" in error_msg.lower():
            raise HTTPException(
                status_code=503,
                detail="Music database not yet populated. Please wait for data import to complete."
            )
        
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching recently played tracks: {error_msg}"
        )


# -----------------------------
# CDN AUDIO SERVING ENDPOINT
# -----------------------------

# Base path for audio assets
AUDIO_ASSETS_PATH = Path(__file__).parent / "assets" / "audio"

@app.get("/cdn/audio/{track_id}.mp3", summary="CDN Audio File Serving")
def serve_audio_file(
    track_id: str,
    request: Request
):
    """
    Serves audio files from the local assets/audio directory.
    Supports HTTP Range requests for streaming.
    This simulates a real CDN serving audio content.
    """
    # Construct file path
    audio_file = AUDIO_ASSETS_PATH / f"{track_id}.mp3"
    
    # Check if file exists
    if not audio_file.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Audio file for track '{track_id}' not found"
        )
    
    # Get file size
    file_size = audio_file.stat().st_size
    
    # Handle Range requests for streaming
    range_header = request.headers.get("Range")
    
    if range_header:
        # Parse range header (e.g., "bytes=0-1023")
        try:
            range_match = range_header.replace("bytes=", "").split("-")
            start = int(range_match[0]) if range_match[0] else 0
            end = int(range_match[1]) if range_match[1] else file_size - 1
            
            # Validate range
            if start < 0 or end >= file_size or start > end:
                raise HTTPException(status_code=416, detail="Range Not Satisfiable")
            
            # Calculate content length
            content_length = end - start + 1
            
            # Read file chunk
            with open(audio_file, "rb") as f:
                f.seek(start)
                chunk = f.read(content_length)
            
            # Return partial content response
            headers = {
                "Content-Range": f"bytes {start}-{end}/{file_size}",
                "Accept-Ranges": "bytes",
                "Content-Length": str(content_length),
                "Content-Type": "audio/mpeg"
            }
            
            return Response(
                content=chunk,
                status_code=206,  # Partial Content
                headers=headers,
                media_type="audio/mpeg"
            )
        except (ValueError, IndexError):
            # Invalid range header, serve full file
            pass
    
    # Serve full file (no range request or invalid range)
    return FileResponse(
        path=audio_file,
        media_type="audio/mpeg",
        headers={
            "Accept-Ranges": "bytes",
            "Content-Length": str(file_size)
        }
    )


# -----------------------------
# STREAMING ENDPOINT (Region-restricted)
# -----------------------------

@app.get("/stream/{track_id}", summary="Get Streaming URL for Track")
def get_streaming_url(
    track_id: str,
    request: Request,
    current_user: User = Depends(get_current_user)
):
    """
    Returns a region-restricted streaming URL for a track.
    Checks user region and track metadata in Neo4j.
    Uses Redis cache for track metadata and region restrictions.
    Returns a mock streaming URL instead of real audio files.
    """
    try:
        # Normalize user region first for consistent caching and checking
        user_region_normalized = current_user.region.upper().strip()
        
        # Map common region names to codes
        region_mapping = {
            "CANADA": "CA",
            "CA": "CA",
            "UNITED STATES": "US",
            "US": "US",
            "USA": "US",
            "UNITED STATES OF AMERICA": "US"
        }
        
        user_region_code = region_mapping.get(user_region_normalized, user_region_normalized)
        # Use normalized region code for cache key (lowercase for consistency)
        user_region_cache = user_region_code.lower()
        
        # Check cached region restriction first (using normalized region code)
        cached_restriction = get_cached_region_restriction(track_id, user_region_cache)
        if cached_restriction is False:
            raise HTTPException(
                status_code=403,
                detail="This track is not available in your region"
            )
        
        # Get track metadata (check cache first)
        track_data = get_cached_track_metadata(track_id)
        
        if not track_data:
            # Cache miss - fetch from Neo4j
            track_result = run_query(get_track_for_streaming_query, {
                "track_id": track_id
            })
            if not track_result:
                raise HTTPException(
                    status_code=404,
                    detail=f"Track with ID '{track_id}' not found"
                )
            
            track_data = track_result[0].get("result", {})


            track_uri = track_data.get("track_uri")

            if not track_uri or not str(track_uri).strip():
                # Example royalty-free direct MP3 stream
                track_uri = "https://w.soundcloud.com/player/?url=https%3A//api.soundcloud.com/tracks/soundcloud%3Atracks%3A2223182228&color=%23ff5500&auto_play=true&hide_related=false&show_comments=false&show_user=false&show_reposts=false&show_teaser=false"

            # Cache track metadata
            cache_track_metadata(track_id, track_data)
        
        # Check if track is playable
        # Note: If AllowedRegions is set, we use that for restrictions instead of TrackIsPlayable
        # This allows region-based restrictions to work even if TrackIsPlayable is False
        track_is_playable = track_data.get("track_is_playable", "True")
        allowed_regions = track_data.get("allowed_regions")
        
        # Only check TrackIsPlayable if AllowedRegions is not set (backward compatibility)
        # If AllowedRegions is set, we rely on region restrictions instead
        if not allowed_regions and track_is_playable and track_is_playable.lower() == "false":
            # Don't cache this as a region restriction - it's a playability issue, not region
            raise HTTPException(
                status_code=403,
                detail="This track is not available for streaming"
            )
        
        # Region restriction logic
        # Check if track has AllowedRegions property
        allowed_regions = track_data.get("allowed_regions")
        
        if allowed_regions:
            # Parse allowed regions (can be string like "CA,US" or array)
            if isinstance(allowed_regions, str):
                # Handle comma-separated string
                allowed_regions_list = [r.strip().upper() for r in allowed_regions.split(",")]
            elif isinstance(allowed_regions, list):
                # Handle array
                allowed_regions_list = [r.upper() if isinstance(r, str) else str(r).upper() for r in allowed_regions]
            else:
                allowed_regions_list = []
            
            # Check if user's region code is in allowed regions
            # (user_region_code already normalized above)
            is_allowed = user_region_code in allowed_regions_list
        else:
            # If no AllowedRegions specified, allow all regions (backward compatibility)
            is_allowed = True
        
        # Only cache region restriction if we haven't already checked
        if cached_restriction is None:
            cache_region_restriction(track_id, user_region_cache, is_allowed)
        
        if not is_allowed:
            raise HTTPException(
                status_code=403,
                detail="This track is not available in your region"
            )
        
        # Check if audio file exists in assets
        audio_file = AUDIO_ASSETS_PATH / f"{track_id}.mp3"
        audio_exists = audio_file.exists()
        
        if audio_exists:
            # Generate actual CDN URL pointing to the local audio file
            # Use the base URL from the request
            base_url = str(request.base_url).rstrip("/")
            cdn_audio_url = f"{base_url}/cdn/audio/{track_id}.mp3"
            
            return {
                "track_id": track_id,
                "track_name": track_data.get("track_name", "Unknown Track"),
                "artist_name": track_data.get("artist_name", "Unknown Artist"),
                "album_name": track_data.get("album_name", "Unknown Album"),
                "streaming_url": track_uri,
                "cdn_edge_node": "local-cdn",
                "region": user_region_code,
                "format": "mp3",
                "bitrate": "320kbps",
                "message": "CDN streaming URL generated. Audio file available for streaming."
            }
        else:
            # Fallback to mock CDN URL if audio file doesn't exist
            cdn_result = generate_streaming_url(
                track_id=track_id,
                region_code=user_region_code,
                username=current_user.username,
                format="mp3",
                bitrate="320kbps"
            )
            
            return {
                "track_id": track_id,
                "track_name": track_data.get("track_name", "Unknown Track"),
                "artist_name": track_data.get("artist_name", "Unknown Artist"),
                "album_name": track_data.get("album_name", "Unknown Album"),
                "streaming_url": track_uri,
                "cdn_edge_node": cdn_result["edge_node"],
                "region": user_region_code,
                "expires_at": cdn_result["expires_at"],
                "format": cdn_result["format"],
                "bitrate": cdn_result["bitrate"],
                "cdn_token": cdn_result["token"],
                "message": "CDN streaming URL generated. Audio file not found, using mock URL."
            }
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_msg = str(e)
        error_trace = traceback.format_exc()
        print(f"Streaming error: {error_msg}")
        print(f"Traceback: {error_trace}")
        
        raise HTTPException(
            status_code=500,
            detail=f"Error generating streaming URL: {error_msg}"
        )


# -----------------------------
# CACHE MANAGEMENT ENDPOINTS
# -----------------------------

@app.get("/cache/stats", summary="Get Cache Statistics")
def get_cache_statistics(current_user: User = Depends(get_current_user)):
    """
    Returns Redis cache statistics.
    Useful for monitoring and debugging.
    """
    stats = get_cache_stats()
    return {
        "cache_available": is_redis_available(),
        "statistics": stats
    }


@app.delete("/cache/invalidate", summary="Invalidate All Cache")
def invalidate_cache(current_user: User = Depends(get_current_user)):
    """
    Invalidates all cache entries.
    Use with caution - this will clear all cached data.
    """
    from redis_client import invalidate_all_cache
    
    success = invalidate_all_cache()
    return {
        "message": "Cache invalidated successfully" if success else "Cache invalidation failed or Redis unavailable",
        "success": success
    }
