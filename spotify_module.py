# spotify.py
import os
from spotipy.oauth2 import SpotifyOAuth
import spotipy
from dotenv import load_dotenv

load_dotenv()

def get_spotify_client():
    return SpotifyOAuth(
        client_id=os.getenv("SPOTIPY_CLIENT_ID"),
        client_secret=os.getenv("SPOTIPY_CLIENT_SECRET"),
        redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI"),
        scope="playlist-read-private"
    )

def get_songs_from_playlist(access_token):
    sp = spotipy.Spotify(auth=access_token)
    playlist_link = os.getenv("PLAYLIST_LINK")  # or pass it dynamically
    playlist_id = playlist_link.split("/")[-1].split("?")[0]

    tracks = sp.playlist_tracks(playlist_id)
    songs = []
    for item in tracks["items"]:
        track = item["track"]
        songs.append({
            "name": track["name"],
            "artist": track["artists"][0]["name"],
            "preview": track["preview_url"]
        })
    return songs