
class Song:
    def __init__(self, name, elo=400, preview_url=None):
        self.name = name
        self.elo = elo
        self.preview_url = preview_url
        self.history = []

    def __repr__(self):
        return f"{self.name} (Elo: {self.elo:.1f})"