"""Every constant of the game, except the maze tiles (see maze_cell.py).

 1. TIMES          how long things last
 2. SIZES          tiles, cells and HUD
 3. KEYS           keyboard controls
 4. DIRECTIONS     N, E, S, W
 5. FILES          images in assets/
 6. SPRITE SHEETS  where to cut the images
 7. FIGURES        sprites of Pac-Man and the ghosts
 8. CONFIG RULES   defaults and minimums for config.json
 9. MENU           Main menu optios
"""
from pathlib import Path


# 1. TIMES (in seconds)
# ============================================================

READY_TIME: float = 2.0         # "READY!" on screen
POINTS_TIME: float = 1.0        # points shown after eating a ghost
DEATH_DURATION: float = 1.4            # whole death animation
GHOST_RESPAWN_TIME: float = 5.0
EYES_SPEED: float = 15.0        # tiles per second

MIN_EDIBLE_TIME: float = 1.0
FLASH_TIME: float = 2.0
FLASH_STEP: float = 0.2

FRAME_TIME = 1 / 60             # one frame, at 60 FPS
MAX_DT = 0.05                   # longest step per frame, avoids jumps on lag
ANIMATION_FPS = 10              # sprite changes per second


# 2. SIZES
# ============================================================
# 1 maze cell = 3 x 3 tiles

SCALE: int = 2                  # zoom: 1 image pixel = 2 x 2 on screen

# In the image files, in pixels
MAZE_TILE_SIZE: int = 8
SPRITE_SIZE: int = 16

# On screen, in pixels
CELL_PX: int = MAZE_TILE_SIZE * SCALE       # 1 tile (not 1 cell!)
CELL_TILES: int = 3                         # tiles per cell side (a count)
MAZE_CELL_PX: int = CELL_TILES * CELL_PX    # 1 maze cell
HUD_PX: int = 20 * SCALE                    # height of one HUD strip


# 3. KEYS
# ============================================================

KEY_LEFT, KEY_UP, KEY_RIGHT, KEY_DOWN = 65361, 65362, 65363, 65364
KEY_ESC, KEY_SPACE, KEY_ENTER, KEY_BACKSPACE = 65307, 32, 65293, 65288

KEY_ARROW: set[int] = {KEY_LEFT, KEY_UP, KEY_RIGHT, KEY_DOWN}
KEY_ARROW_DIR: dict[int, str] = {
    KEY_UP: "N",
    KEY_RIGHT: "E",
    KEY_DOWN: "S",
    KEY_LEFT: "W"
}

# Maze colors: how many rows to move down in the maze sheet
FILLED: int = 0
BLUE: int = 3
WHITE: int = 6

# Keys 1, 2 and 3 change the maze color
KEY_PALETTE: dict[int, int] = {
    ord("1"): FILLED,
    ord("2"): BLUE,
    ord("3"): WHITE
}


# 4. DIRECTIONS
# ============================================================

# Walls of a cell: add them up (N + E = 3 means walls on N and E)
N, E, S, W = 1, 2, 4, 8
ALL_WALLS = N | E | S | W       # 15 = closed cell

# Letter -> wall number
DIRECTIONS = {
    "N": 1,
    "E": 2,
    "S": 4,
    "W": 8
}

# Letter -> movement (x, y)
DELTAS = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0)
}

# Letter -> the way back
OPPOSITE: dict[str, str] = {"N": "S", "S": "N", "E": "W", "W": "E"}

# Letter -> sprite name in FIGURES
SPRITE = {
    "N": "up",
    "E": "right",
    "S": "down",
    "W": "left"
}


# 5. FILES
# ============================================================

ASSETS: Path = Path(__file__).parent.parent / "assets"

MAZE_SHEET_FILE: Path = ASSETS / "pacman_main_maze_parts.png"
SPRITE_SHEET_FILE: Path = ASSETS / "pacman_main_sprites.png"
READY_FILE: Path = ASSETS / "ready.xpm"
GHOST_DIGITS_FILE: Path = ASSETS / "ghost_digits.xpm"
FRUIT_DIGITS_FILE: Path = ASSETS / "fruit_digits.xpm"
FONT_FILE: Path = ASSETS / "font.xpm"
LOGO_FILE: Path = ASSETS / "pacman_logo_small.png"
LEVELS_FILE: Path = Path("src/levels.json")


# 6. SPRITE SHEETS (in image pixels)
# ============================================================

# X0 = where the first column starts
MAZE_SHEET_X0: int = 225
SPRITE_SHEET_X0: int = 456

# Maze tiles have a 1 pixel gap between them
MAZE_SHEET_TILE_AND_GAP: int = MAZE_TILE_SIZE + 1

# Dots: (row, col) in the maze sheet
DOT: tuple[int, int] = (2, 13)
POWER: tuple[int, int] = (2, 15)
DOT_TILES: dict[str, tuple[int, int]] = {     # not used yet
    "dot": DOT,
    "power": POWER
}

# Score digits: a new digit starts every 6 pixels
DIGIT_STEP: int = 6
DIGIT_WIDTHS: tuple[int, ...] = (4, 3, 5, 5, 5, 5, 4, 5, 5, 4)    # 0 to 9


# 7. FIGURES
# ============================================================
# Every pair is (row, col) in the sprite sheet.
# Every list is one animation, played in order.

FIGURES: dict[str, dict[str, list[tuple[int, int]]]] = {
    "pac": {
        "right": [(0, 0), (0, 1), (0, 2), (0, 1)],
        "left": [(1, 0), (1, 1), (1, 2), (1, 1)],
        "up": [(2, 0), (2, 1), (2, 2), (2, 1)],
        "down": [(3, 0), (3, 1), (3, 2), (3, 1)],
        "dead": [(0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (0, 8),
                 (0, 9), (0, 10), (0, 11), (0, 12), (0, 13)]
    },
    "blinky": {
        "right": [(4, 0), (4, 1)],
        "left": [(4, 2), (4, 3)],
        "up": [(4, 4), (4, 5)],
        "down": [(4, 6), (4, 7)],
        "scared": [(4, 8), (4, 9), (4, 10), (4, 11)]
    },
    "pinky": {
        "right": [(5, 0), (5, 1)],
        "left": [(5, 2), (5, 3)],
        "up": [(5, 4), (5, 5)],
        "down": [(5, 6), (5, 7)],
        "scared": [(4, 8), (4, 9), (4, 10), (4, 11)]
    },
    "inky": {
        "right": [(6, 0), (6, 1)],
        "left": [(6, 2), (6, 3)],
        "up": [(6, 4), (6, 5)],
        "down": [(6, 6), (6, 7)],
        "scared": [(4, 8), (4, 9), (4, 10), (4, 11)]
    },
    "clyde": {
        "right": [(7, 0), (7, 1)],
        "left": [(7, 2), (7, 3)],
        "up": [(7, 4), (7, 5)],
        "down": [(7, 6), (7, 7)],
        "scared": [(4, 8), (4, 9), (4, 10), (4, 11)]
    },
    "eyes": {
        "right": [(5, 8)],
        "left": [(5, 9)],
        "up": [(5, 10)],
        "down": [(5, 11)]
    },
    "fruits": {
        "cherries": [(3, 3)],
        "strawberry": [(3, 4)],
        "peach": [(3, 5)],
        "apple": [(3, 6)],
        "grapes": [(3, 7)],
        "galaxian": [(3, 8)],
        "bell": [(3, 9)],
        "key": [(3, 10)]
    },
    "points": {
        "ghost": [(8, 0), (8, 1), (8, 2), (8, 3)],
        "fruit": [(9, 0), (9, 1), (9, 2), (9, 3)]
    }
}

DEATH_FRAMES = len(FIGURES["pac"]["dead"])


# 8. CONFIG RULES
# ============================================================
# A wrong or missing value in config.json uses "default".

SCHEMA = {
    "highscore_filename": {"default": "highscores.json", "type": str},
    "lives": {"default": 3, "type": int, "min": 1},
    "pacgum": {"default": 42, "type": int, "min": 1},
    "points_per_pacgum": {"default": 10, "type": int, "min": 5},
    "points_per_super_pacgum": {"default": 50, "type": int, "min": 25},
    "points_per_ghost": {"default": 200, "type": int, "min": 100},
    "seed": {"default": 42, "type": int, "min": 1},
    "level_max_time": {"default": 240, "type": int, "min": 30},
    "edible_duration": {"default": 8000, "type": int, "min": 5000}
}

# Each level in "levels", in cells
LEVEL_SCHEMA = {
    "width": {"default": 14, "type": int, "min": 3},
    "height": {"default": 15, "type": int, "min": 3}
}
DEFAULT_LEVEL_COUNT = 10         # used if "levels" is missing


# 9. MENU
# ============================================================

# Characters in font.xpm, same order as the file
FONT_CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!-./"'
FONT_WHITE, FONT_YELLOW = 0, 1
CHAR_PX: int = 8 * SCALE
MAX_NAME: int = 10
MAX_HUD_FRUITS: int = 7

MENU_ITEMS = ["START GAME", "VIEW HIGHSCORES", "INSTRUCTIONS", "EXIT"]

HELP_LINES = [
    "ARROWS - MOVE",
    "SPACE - PAUSE",
    "ESC - BACK TO MENU",
    "",
    "EAT ALL THE DOTS TO WIN",
    "AVOID THE GHOSTS",
    "BIG DOTS LET YOU EAT GHOSTS",
    "FINISH BEFORE TIME RUNS OUT"
]
