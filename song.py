
class Song:
    def __init__(self, name, elo=400):
        self.name = name
        self.elo = elo
        self.history = []  # almacenar rivales recientes

    def __repr__(self):
        return f"{self.name} (Elo: {self.elo:.1f})"