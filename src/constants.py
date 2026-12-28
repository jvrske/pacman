from pathlib import Path
from figures import FIGURES

ASSETS: Path = Path(__file__).parent.parent / "assets"
MAZE_SHEET_FILE: Path = ASSETS / "pacman_main_maze_parts.png"
SPRITE_SHEET_FILE: Path = ASSETS / "pacman_main_sprites.png"

MAZE_TILE_SIZE: int = 8
MAZE_SHEET_X0: int = 225
MAZE_SHEET_TILE_AND_GAP: int = MAZE_TILE_SIZE + 1   # Tile + gap
SPRITE_SIZE: int = 16
SPRITE_SHEET_X0: int = 456

FILLED: int = 0
BLUE: int = 3
WHITE: int = 6

SCALE: int = 2
CELL_PX: int = MAZE_TILE_SIZE * SCALE
CELL_TILES: int = 3                  # one tile on screen, in pixels
MAZE_CELL_PX: int = CELL_TILES * CELL_PX
MAZE_SIZE: tuple[int, int] = (14, 15)

N, E, S, W = 1, 2, 4, 8              # the wall bits of MazeGenerator
ALL_WALLS = N | E | S | W

WIDTH: int = MAZE_SIZE[0] * CELL_TILES * CELL_PX
HEIGHT: int = MAZE_SIZE[1] * CELL_TILES * CELL_PX

DOT: tuple[int, int] = (2, 13)
POWER: tuple[int, int] = (2, 15)
POWER_TILES: set[tuple[int, int]] = {
    (0, 0),
    (0, MAZE_SIZE[1] - 1),
    (MAZE_SIZE[0] - 1, 0),
    (MAZE_SIZE[0] - 1, MAZE_SIZE[1] - 1)
}
DOT_TILES: dict[str, tuple[int, int]] = {"dot": DOT, "power": POWER}
GHOST_TILES: list[tuple[int, int]] = [
    (0 * CELL_TILES + 1, 0 * CELL_TILES + 1),
    (0 * CELL_TILES + 1, (MAZE_SIZE[1] - 1) * CELL_TILES + 1),
    ((MAZE_SIZE[0] - 1) * CELL_TILES + 1, 0 * CELL_TILES + 1),
    ((MAZE_SIZE[0] - 1) * CELL_TILES + 1, (MAZE_SIZE[1] - 1) * CELL_TILES + 1)
]
CORNER_TARGETS = {
    "pinky": (0 * CELL_TILES + 1, 0 * CELL_TILES + 0),
    "blinky": (0 * CELL_TILES + 1, (MAZE_SIZE[1] - 1) * CELL_TILES + 0),
    "clyde": ((MAZE_SIZE[0] - 1) * CELL_TILES + 1, 0 * CELL_TILES + 2),
    "inky": ((MAZE_SIZE[0] - 1) * CELL_TILES + 1, (MAZE_SIZE[1] - 1) * CELL_TILES + 2)
}
DEATH_FRAMES = len(FIGURES["pac"]["dead"])
DEATH_DURATION = 1.4


KEY_LEFT, KEY_UP, KEY_RIGHT, KEY_DOWN = 65361, 65362, 65363, 65364
KEY_ARROW: set[int] = {KEY_LEFT, KEY_UP, KEY_RIGHT, KEY_DOWN}
KEY_ARROW_DIR: dict[int, str] = {
    KEY_LEFT: "W",
    KEY_DOWN: "S",
    KEY_RIGHT: "E",
    KEY_UP: "N"
}
KEY_ESC, KEY_SPACE = 65307, 32
KEY_PALETTE: dict[int, int] = {ord("1"): FILLED,
                               ord("2"): BLUE,
                               ord("3"): WHITE}
