# main.py
from flask import Flask, request, redirect, render_template, session
from spotify_module import get_spotify_client, get_songs_from_playlist
import os

app = Flask(__name__)
# Use a stable secret key to ensure session cookies remain valid across redirects and reloader processes
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-me")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/auth")
def auth():
    playlist = request.args.get("playlist")
    if not playlist:
        return "Playlist not provided", 400
    session["playlist_link"] = playlist  # save it in session
    sp_oauth = get_spotify_client()
    auth_url = sp_oauth.get_authorize_url()
    return redirect(auth_url)

@app.route("/callback")
def callback():
    code = request.args.get("code")
    if not code:
        return "No code returned from Spotify", 400

    sp_oauth = get_spotify_client()
    access_token = sp_oauth.get_access_token(code, as_dict=False)  # get token string
    playlist_link = session.get("playlist_link")
    if not playlist_link:
        return "Playlist not found in session", 400

    songs = get_songs_from_playlist(access_token, playlist_link)
    return render_template("game.html", songs=songs)

if __name__ == "__main__":
    # Disable the reloader to avoid multiple processes with different secret keys in debug
    app.run(port=8888, debug=True, use_reloader=False)