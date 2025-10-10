import random
import pandas as pd

def expectancy(song1_rating, song2_rating):
    # Expected score of player/song1 vs song2 per Elo formula
    exponent = (song2_rating - song1_rating) / 400
    song_expectancy = 1 / (1 + 10**exponent)
    return song_expectancy

def new_rating(current_rating, game_result, song1_expectancy, sensibility=32):
    new_rating = current_rating + sensibility*(game_result-song1_expectancy)
    return new_rating

def simulate_game(song_a, song_b):
    expected_a = expectancy(song_a.elo, song_b.elo)
    expected_b = 1 - expected_a

    winner = song_a if random.random() < expected_a else song_b
    loser = song_b if winner == song_a else song_a

    song_a.elo = new_rating(song_a.elo, 1 if song_a == winner else 0, expected_a)
    song_b.elo = new_rating(song_b.elo, 1 if song_b == winner else 0, expected_b)

    return winner, loser

def find_match(song, all_songs, recent_limit=3):
    """Busca oponente con Elo cercano, evitando repeticiones recientes."""
    candidates = [
        s for s in all_songs
        if s != song and s.name not in song.history
    ]

    # rango inicial
    for rng in [200, 400, 800]:
        possible = [s for s in candidates if abs(s.elo - song.elo) <= rng]
        if possible:
            rival = random.choice(possible)
            # registrar enfrentamiento en la historia
            song.history.append(rival.name)
            rival.history.append(song.name)
            song.history = song.history[-recent_limit:]
            rival.history = rival.history[-recent_limit:]
            return rival
    return None

def simulate_tournament(songs, rounds=100):
    """Corre múltiples rondas automáticas."""
    for _ in range(rounds):
        song_a = random.choice(songs)
        song_b = find_match(song_a, songs)
        if song_b:
            simulate_game(song_a, song_b)

def save_to_csv(songs, output_path="simulation_results.csv"):
    df = pd.DataFrame({
        "name": [s.name for s in songs],
        "elo": [s.elo for s in songs]
    })
    df.sort_values(by="elo", ascending=False, inplace=True)
    df.to_csv(output_path, index=False)
    print(f"✅ Results saved to {output_path}")