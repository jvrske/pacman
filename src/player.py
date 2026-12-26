from entity import Entity


class Player(Entity):
    def __init__(self, name: str, location: tuple[int, int], lives: int):
        super().__init__(location, type="pac")
        self.type = "pac"
        self.name = name
        self.lives = lives
        self.home = location

    def respawn(self) -> None:
        self.location = self.home
