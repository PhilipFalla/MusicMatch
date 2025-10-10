import os
from spotipy.oauth2 import SpotifyOAuth
import spotipy
from dotenv import load_dotenv
from song import Song
from urllib.parse import urlparse
from spotipy.exceptions import SpotifyException

load_dotenv()

def get_spotify_client():
    return SpotifyOAuth(
        client_id=os.getenv("SPOTIPY_CLIENT_ID"),
        client_secret=os.getenv("SPOTIPY_CLIENT_SECRET"),
        redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI"),
        scope="playlist-read-private"
    )

def extract_playlist_id(link_or_id: str) -> str:
    """Extract a Spotify playlist ID from a full URL or return the input if it already looks like an ID."""
    if not link_or_id:
        return ""
    # If it's a URL, parse the path
    try:
        parsed = urlparse(link_or_id)
        path = parsed.path or ""
        # Expected path: /playlist/{id}
        if "/playlist/" in path:
            last = path.rstrip("/").split("/")[-1]
            return last
    except Exception:
        pass
    # Fallback: strip querystring if any (handles already-pasted URLs without scheme)
    core = link_or_id.split("/")[-1]
    core = core.split("?")[0]
    return core

def get_songs_from_playlist(access_token, playlist_input):
    sp = spotipy.Spotify(auth=access_token)
    playlist_id = extract_playlist_id(playlist_input)
    if not playlist_id:
        return []

    try:
        response = sp.playlist_tracks(playlist_id)
    except SpotifyException as e:
        # Bubble up a clearer error for callers
        raise RuntimeError(f"Failed to fetch playlist '{playlist_id}': {e}")
    items = response.get("items", [])
    songs = []
    for item in items:
        track = item.get("track") or {}
        # Skip invalid or local items
        if not track or track.get("is_local"):
            continue
        if track.get("type") != "track":
            continue

        name = track.get("name")
        artist_name = None
        artists = track.get("artists") or []
        if artists:
            artist_name = artists[0].get("name")
        # Prefer external_urls, fallback to constructing from id or uri
        spotify_link = track.get("external_urls", {}).get("spotify")
        if not spotify_link:
            track_id = track.get("id")
            if track_id:
                spotify_link = f"https://open.spotify.com/track/{track_id}"
            else:
                uri = track.get("uri")  # e.g., spotify:track:11dFghVXANMlKmJXsNCbNl
                if uri and ":" in uri:
                    parts = uri.split(":")
                    if len(parts) == 3 and parts[1] == "track" and parts[2]:
                        spotify_link = f"https://open.spotify.com/track/{parts[2]}"
        # Try to capture an album image (prefer 300x300 if available)
        image_url = None
        album = track.get("album") or {}
        images = album.get("images") or []
        if images:
            # Spotify returns images sorted largest->smallest; pick a medium/small if present
            # Try to pick ~300px if available, else first
            candidates = sorted(images, key=lambda x: abs((x.get("width") or 0) - 300))
            image_url = (candidates[0] or {}).get("url") if candidates else None

        if not name:
            continue
        songs.append(Song(name=name, spotify_link=spotify_link, artist=artist_name, image_url=image_url))
    return songs