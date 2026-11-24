from mazegenerator import MazeGenerator
from typing import cast
import sys


DIRECTIONS = {
    "N": 1,
    "E": 2,
    "S": 4,
    "W": 8
}


class Board:
    """wraps a MazeGenerator instance and exposes wall/position queries"""

    def __init__(self, width: int, height: int, seed: int,
                 perfect: bool = False) -> None:

        self.maze_gen = MazeGenerator(size=(width, height), perfect=perfect,
                                      entry_cell=(width // 2 + 4, height // 2),
                                      seed=seed)

    @property
    def entry(self) -> tuple[int, int]:
        """return the (x, y) cell where the player starts"""
        return cast(tuple, self.maze_gen.maze_entry)

    @property
    def exit(self) -> tuple[int, int]:
        """return the (x, y) cell marking the level's exit"""
        return cast(tuple, self.maze_gen.maze_exit)

    def has_walls(self, x: int, y: int, direction: str) -> bool:
        """check whether cell (x, y) has a wall in the given direction

        Args:
            x: Column index.
            y: Row index.
            direction: One of "N", "E", "S", "W".

        Returns:
            True if movement in that direction is blocked.
        """

        value = self.maze_gen.maze[y][x]
        d = DIRECTIONS.get(direction)
        if d is None:
            print(f"Invalid direction {direction}, please insert a valid one")
            sys.exit(1)

        return cast(bool, value & d != 0)
