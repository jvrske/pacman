from entity import Entity
from maze_loader import Board
from figures import FIGURES

DELTAS = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0)
}


class Ghost(Entity):
    def __init__(self, name: str, location: tuple[int, int]):
        super().__init__(location, type=name, speed=3.5)
        self.name = name
        self.edible = False
        self.home = location

    def decide_direction(self, player_loc: tuple[int, int], board: Board) -> str:
        candidates = {}

        if self.can_move("N", board):
            dx, dy = DELTAS["N"]
            new_pos = (self.location[0] + dx, self.location[1] + dy)
            dist = self.calc_dist(new_pos, player_loc)
            candidates["N"] = dist
        if self.can_move("E", board):
            dx, dy = DELTAS["E"]
            new_pos = (self.location[0] + dx, self.location[1] + dy)
            dist = self.calc_dist(new_pos, player_loc)
            candidates["E"] = dist
        if self.can_move("S", board):
            dx, dy = DELTAS["S"]
            new_pos = (self.location[0] + dx, self.location[1] + dy)
            dist = self.calc_dist(new_pos, player_loc)
            candidates["S"] = dist
        if self.can_move("W", board):
            dx, dy = DELTAS["W"]
            new_pos = (self.location[0] + dx, self.location[1] + dy)
            dist = self.calc_dist(new_pos, player_loc)
            candidates["W"] = dist

        if not self.edible:
            return min(candidates, key=candidates.__getitem__)
        else:
            return max(candidates, key=candidates.__getitem__)

    def calc_dist(self, ghost_loc: tuple[int, int],
                  player_loc: tuple[int, int]) -> int:
        return abs(ghost_loc[0] - player_loc[0]) + abs(ghost_loc[1] - player_loc[1])

    def _sprites(self) -> list[tuple[int, int]]:
        if self.edible:
            return FIGURES[self.type]["scared"][:2]
        return super()._sprites()

    def respawn(self) -> None:
        super().respawn()
        self.edible = False
