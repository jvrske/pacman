from enum import Enum

from entity import Entity
from maze_loader import Board
from constants import DELTAS, FIGURES, OPPOSITE
# from constants import CORNER_TARGETS


class Mode(Enum):
    CHASE = 0
    SCATTER = 1
    SCARE = 2


class Ghost(Entity):
    def __init__(self, name: str, location: tuple[int, int]):
        super().__init__(location, type=name, speed=5.5)
        self.name = name
        self.edible = False
        self.flashing = False
        self.home = location
        self.target: tuple[int, int] = location
        self.mode = Mode.SCATTER
        self.dead_left: float = 0.0

    def decide_direction(self, mode: int, target: tuple[int, int], board: Board) -> str:
        candidates = {}

        if not self.last_direction == "S" and self.can_move("N", board):
            dx, dy = DELTAS["N"]
            new_pos = (self.location[0] + dx, self.location[1] + dy)
            dist = self.calc_dist(new_pos, target)
            candidates["N"] = dist
        if not self.last_direction == "W" and self.can_move("E", board):
            dx, dy = DELTAS["E"]
            new_pos = (self.location[0] + dx, self.location[1] + dy)
            dist = self.calc_dist(new_pos, target)
            candidates["E"] = dist
        if not self.last_direction == "N" and self.can_move("S", board):
            dx, dy = DELTAS["S"]
            new_pos = (self.location[0] + dx, self.location[1] + dy)
            dist = self.calc_dist(new_pos, target)
            candidates["S"] = dist
        if not self.last_direction == "E" and self.can_move("W", board):
            dx, dy = DELTAS["W"]
            new_pos = (self.location[0] + dx, self.location[1] + dy)
            dist = self.calc_dist(new_pos, target)
            candidates["W"] = dist

        if not candidates and self.last_direction is not None:   # dead end
            return OPPOSITE[self.last_direction]
        if not self.edible:
            return min(candidates, key=candidates.__getitem__)
        else:
            return max(candidates, key=candidates.__getitem__)

    def calc_dist(self, ghost_loc: tuple[int, int],
                  player_loc: tuple[int, int]) -> int:
        return abs(ghost_loc[0] - player_loc[0]) + abs(ghost_loc[1] - player_loc[1])

    def change_mode(self, mode: int) -> None:
        if mode == 0:
            self.mode = Mode.CHASE
        elif mode == 1:
            self.mode = Mode.SCATTER
        elif mode == 2:
            self.mode = Mode.SCARE

    def _sprites(self) -> list[tuple[int, int]]:
        if self.edible:
            sprites = FIGURES[self.type]["scared"]
            if self.flashing:
                return sprites[2:]   # white sprites
            return sprites[:2]       # blue sprites
        return super()._sprites()

    def update(self, dt: float) -> None:
        self.cur_speed = self.speed * 0.7 if self.edible else self.speed
        return super().update(dt)

    def respawn(self) -> None:
        super().respawn()
        self.edible = False
        self.dead_left = 0.0


class Blinky(Ghost):
    def __init__(self, location: tuple[int, int]):
        self.elroy = False
        super().__init__("blinky", location)

    def decide_direction(self, mode: int, target: tuple[int, int], board: Board) -> str:
        remaining_gums = len(board.pacgums) + len(board.superpacgum)
        ten_percent = board.total_gums * 0.1
        if mode == 1 and remaining_gums >= ten_percent:
            target = self.target
        return super().decide_direction(mode, target, board)


class Pinky(Ghost):
    def __init__(self, location: tuple[int, int]):
        super().__init__("pinky", location)
        # self.target: tuple[int, int] = CORNER_TARGETS["pinky"]

    def decide_direction(self, mode: int, target: tuple[int, int], board: Board) -> str:
        if mode == 1:
            target = self.target
        return super().decide_direction(mode, target, board)


class Inky(Ghost):
    def __init__(self, location: tuple[int, int]):
        super().__init__("inky", location)
        # self.target: tuple[int, int] = CORNER_TARGETS["inky"]

    def decide_direction(self, mode: int, target: tuple[int, int], board: Board) -> str:
        if mode == 1:
            target = self.target
        return super().decide_direction(mode, target, board)


class Clyde(Ghost):
    def __init__(self, location: tuple[int, int]):
        super().__init__("clyde", location)
        # self.target: tuple[int, int] = CORNER_TARGETS["clyde"]

    def decide_direction(self, mode: int, target: tuple[int, int], board: Board) -> str:
        if mode == 1:
            target = self.target
        return super().decide_direction(mode, target, board)
