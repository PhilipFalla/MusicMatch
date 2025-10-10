import os
from spotify_module import get_spotify_client, get_songs_from_playlist, extract_playlist_id
from utils import simulate_tournament, save_to_csv, graph_elo_distribution


def prompt_for_access_token():
    sp_oauth = get_spotify_client()
    auth_url = sp_oauth.get_authorize_url()
    print("Open this URL in your browser to authorize:")
    print(auth_url)
    print()
    print("After authorizing, you'll be redirected to your configured redirect URI.")
    print("Copy the 'code' parameter from that URL and paste it here.")
    code = input("Enter the 'code' value: ").strip()
    if not code:
        raise RuntimeError("No authorization code provided.")
    # get_access_token returns a token string when as_dict=False
    token = sp_oauth.get_access_token(code, as_dict=False)
    return token


def main():
    playlist_input = input("Enter your playlist URL: ").strip()
    if not playlist_input:
        print("No playlist provided. Exiting.")
        return

    try:
        access_token = prompt_for_access_token()
    except Exception as e:
        print(f"Failed to obtain access token: {e}")
        return

    try:
        # Accept full URL or ID
        playlist_id = extract_playlist_id(playlist_input)
        songs = get_songs_from_playlist(access_token, playlist_id)
    except Exception as e:
        print(f"Failed to fetch playlist tracks: {e}")
        return

    if not songs:
        print("No songs found in the playlist.")
        return

    print(f"Fetched {len(songs)} songs. Running simulation rounds...")
    # Run default number of rounds defined in utils.simulate_tournament
    simulate_tournament(songs)

    output_path = os.path.join("MusicMatch", "Results", "simulation_results.csv")
    try:
        save_to_csv(songs, output_path=output_path)
        graph_elo_distribution(songs, output_dir=os.path.join("MusicMatch", "Results"), filename="elo_distribution.png")
        print(f"Saved simulation results to {output_path} and histogram image to MusicMatch/Results/elo_distribution.png")
    except Exception as e:
        print(f"Failed to save results: {e}")


if __name__ == "__main__":
    main()


