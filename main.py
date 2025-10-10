# main.py
from flask import Flask, request, redirect, render_template, session
from spotify_module import get_spotify_client, get_songs_from_playlist

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/auth")
def auth():
    playlist = request.args.get("playlist")
    session["playlist_link"] = playlist  # save it in session
    sp_oauth = get_spotify_client()
    auth_url = sp_oauth.get_authorize_url()
    return redirect(auth_url)

@app.route("/callback")
def callback():
    sp_oauth = get_spotify_client()
    code = request.args.get("code")
    token_info = sp_oauth.get_access_token(code)
    access_token = token_info["access_token"]

    playlist_link = session.get("playlist_link")
    if not playlist_link:
        return "Playlist not found in session", 400

    songs = get_songs_from_playlist(access_token, playlist_link)
    return render_template("game.html", songs=songs)

if __name__ == "__main__":
    app.run(port=8888, debug=True)