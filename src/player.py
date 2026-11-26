from entity import Entity
from maze_loader import Board


class Player(Entity):
    def __init__(self, name: str, location: tuple[int, int], board: Board,
                 lives: int):
        super().__init__(location, board)
        self.name = name
        self.lives = lives
        self.home = location

    def respawn(self) -> None:
        self.location = self.home
