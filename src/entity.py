from maze_loader import Board
from figures import FIGURES


ANIMATION_FPS = 10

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
    def __init__(self, location: tuple[int, int], type: str, speed: float):
        self.type = type
        self.location = location
        self.home = location
        self.sprite_dir: str = "left"
        self.speed = speed                  # tiles per second
        self.cur_speed = speed
        self.direction: str | None = None   # None = standing on a tile
        self.last_direction: str | None = None
        self.progress: float = 0.0          # 0.0 = start, 1.0 = next tile
        self.anim_time: float = 0.0         # second spent walking

    def can_move(self, direction: str, board: Board) -> bool:
        return not board.has_walls(self.location[0], self.location[1],
                                   direction)

    def move(self, direction: str | None, board: Board) -> None:
        """Start walking to the next tile, if not already walking."""
        if self.direction is not None:
            return
        if direction is not None and self.can_move(direction, board):
            self.direction = direction
            self.last_direction = direction
            self.sprite_dir = SPRITE[direction]

    def update(self, dt: float) -> None:
        """Advance a little bit every frame."""
        if self.direction is None:
            self.progress = 0.0
            return
        self.anim_time += dt
        self.progress += self.cur_speed * dt
        if self.progress >= 1.0:            # arrived at the next tile
            dx, dy = DELTAS[self.direction]
            self.location = (self.location[0] + dx, self.location[1] + dy)
            self.progress -= 1.0            # keep the leftover
            self.direction = None

    def _sprites(self) -> list[tuple[int, int]]:
        """The list of sprites to loop through."""
        return FIGURES[self.type][self.sprite_dir]

    def sprite(self) -> tuple[int, int]:
        """sprite to draw right now"""
        sprites = self._sprites()
        i = int(self.anim_time * ANIMATION_FPS) % len(sprites)
        return sprites[i]

    @property
    def position(self) -> tuple[float, float]:
        """Exact position, used for drawing and collisions."""
        if self.direction is None:
            return self.location
        dx, dy = DELTAS[self.direction]
        return (self.location[0] + dx * self.progress,
                self.location[1] + dy * self.progress)

    def respawn(self) -> None:
        self.location = self.home
        self.direction = None
        self.last_direction = None
        self.progress = 0.0
