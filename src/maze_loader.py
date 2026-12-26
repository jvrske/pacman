from mazegenerator import MazeGenerator
from constants import CELL_TILES
from typing import cast
import sys


DIRECTIONS = {
    "N": 1,
    "E": 2,
    "S": 4,
    "W": 8
}


class Board:
    """wraps a MazeGenerator instance and exposes wall and position queries

    Attributes:
        maze_gen: The MazeGenerator instance used to generate the maze
        pacgums: Set of coordinates containing regular pac-gums
        superpacgum: Set of coordinates containing super pac-gums
        width: Width of the maze in cells
        height: Height of the maze in cells
    """

    def __init__(self, width: int, height: int, seed: int,
                 perfect: bool = False) -> None:
        """initialize the board and generate the maze

        Args:
            width: Number of columns in the maze
            height: Number of rows in the maze
            seed: Seed used for maze generation
            perfect: Whether to generate a perfect maze
        """

        self.maze_gen = MazeGenerator(size=(width, height), perfect=perfect,
                                      entry_cell=(width // 2 + 4, height // 2),
                                      seed=seed)
        self.pacgums: set[tuple[int, int]] = set()
        self.superpacgum: set[tuple[int, int]] = set()
        self.width = width
        self.height = height
        self.place_pacgums()

    @property
    def entry(self) -> tuple[int, int]:
        """return the (x, y) coordinates of the player's starting cell"""
        return cast(tuple, self.maze_gen.maze_entry)

    @property
    def exit(self) -> tuple[int, int]:
        """return the (x, y) coordinates of the maze's exit cell"""
        return cast(tuple, self.maze_gen.maze_exit)

    def has_walls(self, x: int, y: int, direction: str) -> bool:
        """check whether a cell has a wall in the specified direction

        Args:
            x: Column index of the cell
            y: Row index of the cell
            direction: Direction to check ("N", "E", "S", or "W")

        Returns:
            true if movement in the specified direction is blocked,
            False otherwise

        Raises:
            systemExit: If an invalid direction is provided
        """

        value = self.maze_gen.maze[y][x]
        d = DIRECTIONS.get(direction)
        if d is None:
            print(f"Invalid direction {direction}, please insert a valid one")
            sys.exit(1)

        return cast(bool, value & d != 0)

    def place_pacgums(self) -> None:
        """place regular and super pac-gums throughout the maze

        regular pac-gums are placed in accessible cells, excluding the
        player's entry cell and cells without openings

        super pac-gums are placed in the four corner cells of the maze
        """
        edges = [
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1)
        ]

        for y, row in enumerate(self.maze_gen.maze):
            for x, cell in enumerate(row):
                if cell == 15:
                    continue
                elif (x, y) == self.entry:
                    continue
                cx, cy = x * CELL_TILES + 1, y * CELL_TILES + 1
                coord = (cx, cy)
                if coord in edges:
                    self.superpacgum.add(coord)
                else:
                    self.pacgums.add(coord)
                for wall, (dx, dy) in (
                     (DIRECTIONS["N"], (0, -1)),
                     (DIRECTIONS["E"], (1, 0)),
                     (DIRECTIONS["S"], (0, 1)),
                     (DIRECTIONS["W"], (-1, 0))):
                    if not cell & wall:
                        coord = (cx + dx, cy + dy)
                        if coord in edges:
                            self.superpacgum.add(coord)
                        else:
                            self.pacgums.add(coord)

    def eat(self, position: tuple[int, int]) -> int:
        if position in self.pacgums:
            self.pacgums.remove(position)
            return 1
        if position in self.superpacgum:
            self.superpacgum.remove(position)
            return 2
        else:
            return 0
