import random

def expectancy(song1_rating, song2_rating):
    exponent = (song1_rating - song2_rating) / 400
    song_expectancy = 1 / (1 + 10**exponent)
    return song_expectancy

def new_rating(current_rating, game_result, song1_expectancy, sensibility=32):
    new_rating = current_rating + sensibility*(game_result-song1_expectancy)
    return new_rating


def simulate_game(song1_rating, song2_rating):
    song1_expectancy = expectancy(song1_rating, song2_rating)
    song2_expectancy = 1 - song1_expectancy

    match = random.random()

    if match <= song1_expectancy:
        new_rating(song1_rating, 1, song1_expectancy)
        new_rating(song2_rating, 0, song2_expectancy)
        return 1
    
    else:
        new_rating(song1_rating, 0, song1_expectancy)
        new_rating(song2_rating, 1, song2_expectancy)
        return 0