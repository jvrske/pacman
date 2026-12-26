from maze_loader import Board


SPRITE = {
    "N": "up",
    "E": "right",
    "S": "down",
    "W": "left"
}

DELTAS = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0)
}


class Entity:
    def __init__(self, location: tuple[int, int], type: str):
        self.type = type
        self.location = location
        self.home = location
        self.sprite_dir: str = "right"

    def can_move(self, direction: str,  board: Board) -> bool:
        return board.has_walls(self.location[0], self.location[1],
                               direction) == 0

    def move(self, direction: str, board: Board) -> None:
        if self.can_move(direction, board):
            dx, dy = DELTAS[direction]
            self.sprite_dir = SPRITE[direction]
            self.location = (self.location[0] + dx, self.location[1] + dy)
