from maze_loader import Board


DELTAS = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0)
}


class Player:
    def __init__(self, name: str, location: tuple[int, int], board: Board):
        self.name = name
        self.location = location
        self.board = board

    def can_move(self, direction: str) -> bool:
        return self.board.has_walls(self.location[0], self.location[1],
                                    direction) == 0

    def move(self, direction: str) -> None:
        if self.can_move(direction):
            dx, dy = DELTAS[direction]
            self.location = (self.location[0] + dx, self.location[1] + dy)
