from spotipy.oauth2 import SpotifyOAuth
import spotipy
from song import Song

def load_songs_from_playlist(playlist_url: str, scope="playlist-read-private") -> list:
    # Use env variables or set credentials manually
    sp_oauth = SpotifyOAuth(
        scope=scope,
        open_browser=True  # let it open browser automatically
    )
    sp = spotipy.Spotify(auth_manager=sp_oauth)

    # Extract playlist ID
    if "playlist/" not in playlist_url:
        raise ValueError("Invalid Spotify playlist URL")
    playlist_id = playlist_url.split("playlist/")[-1].split("?")[0]

    # Fetch all tracks
    results = sp.playlist_tracks(playlist_id)
    tracks = results["items"]
    while results["next"]:
        results = sp.next(results)
        tracks.extend(results["items"])

    # Build Song objects
    songs = []
    for item in tracks:
        track = item["track"]
        if track:
            name = track["name"]
            artist = track["artists"][0]["name"]
            preview_url = track.get("preview_url")
            songs.append(Song(f"{name} - {artist}", preview_url=preview_url))

    print(f"✅ Loaded {len(songs)} songs")
    return songs
