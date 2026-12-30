from mazegenerator import MazeGenerator
from constants import ALL_WALLS, CELL_TILES, DIRECTIONS
from typing import cast
import sys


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
                                      entry_cell=((width - 1) // 2, (height - 1) // 2),
                                      seed=seed)
        self.maze_path: list[list[int]] = self.create_path(self.maze_gen.maze)
        self.pacgums: set[tuple[int, int]] = set()
        self.superpacgum: set[tuple[int, int]] = set()
        self.width = width
        self.height = height
        self.place_pacgums()
        self.total_gums: int = len(self.pacgums) + len(self.superpacgum)

    @property
    def entry(self) -> tuple[int, int]:
        """return the (x, y) coordinates of the player's starting cell"""
        x, y = self.maze_gen.maze_entry
        x = x * CELL_TILES + 1
        y = y * CELL_TILES + 1
        return (x, y)

    @property
    def exit(self) -> tuple[int, int]:
        """return the (x, y) coordinates of the maze's exit cell"""
        return cast(tuple, self.maze_gen.maze_exit)

    def create_path(self, maze: list[list[int]]) -> list[list[int]]:
        """expand the maze into a grid of 3x3 tiles per cell

        The center tile keeps the value of the cell, each open side becomes
        a corridor tile and every other tile is fully walled (15)

        Args:
            maze: Grid of wall values, one per cell

        Returns:
            grid of wall values, one per tile
        """
        maze_path: list[list[int]] = [
            [ALL_WALLS] * (len(maze[0]) * CELL_TILES)
            for _ in range(len(maze) * CELL_TILES)
        ]
        vertical = DIRECTIONS["E"] | DIRECTIONS["W"]
        horizontal = DIRECTIONS["N"] | DIRECTIONS["S"]

        for y, row in enumerate(maze):
            for x, cell in enumerate(row):
                cx, cy = x * CELL_TILES + 1, y * CELL_TILES + 1
                maze_path[cy][cx] = cell
                for wall, (dx, dy), corridor in (
                        (DIRECTIONS["N"], (0, -1), vertical),
                        (DIRECTIONS["E"], (1, 0), horizontal),
                        (DIRECTIONS["S"], (0, 1), vertical),
                        (DIRECTIONS["W"], (-1, 0), horizontal)):
                    if not cell & wall:
                        maze_path[cy + dy][cx + dx] = corridor
        return maze_path

    def has_walls(self, x: int, y: int, direction: str) -> bool:
        """check whether a tile has a wall in the specified direction

        Args:
            x: Column index of the tile
            y: Row index of the tile
            direction: Direction to check ("N", "E", "S", or "W")

        Returns:
            true if movement in the specified direction is blocked,
            False otherwise

        Raises:
            systemExit: If an invalid direction is provided
        """

        value = self.maze_path[y][x]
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
        left, top = 1, 1
        right = (self.width - 1) * CELL_TILES + 1
        bottom = (self.height - 1) * CELL_TILES + 1
        edges = [
            (left, top),
            (right, top),
            (left, bottom),
            (right, bottom)
        ]

        for y, row in enumerate(self.maze_gen.maze):
            for x, cell in enumerate(row):
                if cell == ALL_WALLS:
                    continue
                elif (x, y) == self.maze_gen.maze_entry:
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
