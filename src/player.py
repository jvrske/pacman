from entity import Entity
from constants import KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT


class Player(Entity):
    def __init__(self, name: str, location: tuple[int, int], lives: int):
        super().__init__(location, type="pac", speed=4.0)
        self.type = "pac"
        self.name = name
        self.lives = lives
        self.home = location

    def key_pressed(self, keycode: int) -> None:
        if keycode == KEY_LEFT:
            self.direction = "W"
        elif keycode == KEY_DOWN:
            self.direction = "S"
        elif keycode == KEY_RIGHT:
            self.direction = "E"
        elif keycode == KEY_UP:
            self.direction = "N"
