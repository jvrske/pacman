from entity import Entity
from maze_loader import Board


class Player(Entity):
    def __init__(self, name: str, location: tuple[int, int], board: Board):
        super().__init__(location, board)
        self.name = name
