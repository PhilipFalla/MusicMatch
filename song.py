
class Song:
    def __init__(self, name, artist="", elo=400, spotify_link=None, image_url=None, history=None):
        self.name = name
        self.artist = artist
        self.elo = elo
        self.spotify_link = spotify_link
        self.image_url = image_url
        self.history = [] if history is None else history

    def __repr__(self):
        return f"{self.name} (Elo: {self.elo:.1f})"