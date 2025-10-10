# main.py
from flask import Flask, request, redirect, render_template, session
import logging
from spotify_module import get_spotify_client, get_songs_from_playlist, extract_playlist_id
from utils import find_match
import random
from utils import save_to_csv
import os

app = Flask(__name__)
# Use a stable secret key to ensure session cookies remain valid across redirects and reloader processes
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-me")

# Basic logging configuration
logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"))
logger = logging.getLogger(__name__)

# Global in-memory store for the current session's songs (Song objects)
songs_data = []

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/auth")
def auth():
    playlist = request.args.get("playlist")
    if not playlist:
        return "Playlist not provided", 400
    # Normalize and save playlist id
    playlist_id = extract_playlist_id(playlist)
    if not playlist_id:
        return "Invalid playlist input", 400
    session["playlist_link"] = playlist_id
    sp_oauth = get_spotify_client()
    # carry playlist via OAuth state to survive cookie/domain differences
    auth_url = sp_oauth.get_authorize_url(state=playlist_id)
    return redirect(auth_url)

@app.route("/callback")
def callback():
    code = request.args.get("code")
    if not code:
        return "No code returned from Spotify", 400

    sp_oauth = get_spotify_client()
    access_token = sp_oauth.get_access_token(code, as_dict=False)  # get token string
    # Try session first; if missing, fall back to OAuth state
    playlist_input = session.get("playlist_link") or request.args.get("state")
    if not playlist_input:
        return "Playlist not found in session", 400

    global songs_data
    songs_data = get_songs_from_playlist(access_token, playlist_input)
    logger.info("Loaded %d songs from playlist %s", len(songs_data), playlist_input)
    logger.debug("Initial ELO snapshot: %s", [(s.name, s.elo) for s in songs_data[:5]])
    return redirect("/game")

@app.route("/game")
def game():
    global songs_data
    if not songs_data:
        return "No songs loaded. Start auth flow first.", 400
    # pick a random anchor and find a close-match rival
    idx_a = random.randrange(len(songs_data))
    song_a = songs_data[idx_a]
    rival_obj = find_match(song_a, songs_data)
    if not rival_obj:
        # fallback: pick any other song
        idx_b = (idx_a + 1) % len(songs_data)
    else:
        # locate rival index
        idx_b = next((i for i, s in enumerate(songs_data) if s.name == rival_obj.name), (idx_a + 1) % len(songs_data))

    # remember the current matchup indices for scoring
    session["current_match"] = {"left": idx_a, "right": idx_b}
    logger.debug("Matchup prepared: left=%s (%.2f) vs right=%s (%.2f)",
                 songs_data[idx_a].name, songs_data[idx_a].elo,
                 songs_data[idx_b].name, songs_data[idx_b].elo)
    # find_match already appends to history and trims; we avoid duplicating here
    return render_template("game.html", left=songs_data[idx_a], right=songs_data[idx_b])

@app.route("/pick", methods=["POST"])
def pick():
    choice = request.form.get("choice")  # 'left' or 'right'
    global songs_data
    current = session.get("current_match") or {}
    if not songs_data or not current or choice not in ("left", "right"):
        logger.warning("Invalid pick state: songs=%d, current=%s, choice=%s", len(songs_data), current, choice)
        return redirect("/game")
    li = current.get("left"); ri = current.get("right")
    if li is None or ri is None or li == ri:
        return redirect("/game")
    a = songs_data[li]
    b = songs_data[ri]
    logger.debug("Before pick: %s(%.2f) vs %s(%.2f), choice=%s", a.name, a.elo, b.name, b.elo, choice)
    # Update ratings using utils.new_rating/expectancy
    from utils import expectancy, new_rating
    expected_a = expectancy(a.elo, b.elo)  # P(A wins)
    expected_b = 1 - expected_a
    if choice == "left":
        old_a, old_b = a.elo, b.elo
        a.elo = new_rating(a.elo, 1, expected_a)
        b.elo = new_rating(b.elo, 0, expected_b)
        logger.info("Pick left: %s %.2f->%.2f | %s %.2f->%.2f", a.name, old_a, a.elo, b.name, old_b, b.elo)
        a.history.append(b.name)
        b.history.append(a.name)
    else:
        old_a, old_b = a.elo, b.elo
        a.elo = new_rating(a.elo, 0, expected_a)
        b.elo = new_rating(b.elo, 1, expected_b)
        logger.info("Pick right: %s %.2f->%.2f | %s %.2f->%.2f", a.name, old_a, a.elo, b.name, old_b, b.elo)
        a.history.append(b.name)
        b.history.append(a.name)
    # keep short history
    a.history = a.history[-3:]
    b.history = b.history[-3:]
    logger.debug("After pick snapshot (first 5): %s", [(s.name, round(s.elo,1)) for s in songs_data[:5]])
    return redirect("/game")

@app.route("/done", methods=["POST"])
def done():
    global songs_data
    logger.info("Done received. Songs stored: %d", len(songs_data))
    if songs_data:
        logger.debug("Saving ELOs: %s", [(s.name, s.elo) for s in songs_data[:10]])
        # Save under MusicMatch/Results
        save_to_csv(songs_data, output_path=os.path.join("MusicMatch", "Results", "game_results.csv"))
    return redirect("/")

if __name__ == "__main__":
    # Disable the reloader to avoid multiple processes with different secret keys in debug
    app.run(port=8888, debug=True, use_reloader=False)