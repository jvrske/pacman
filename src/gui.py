import sys
import time
from enum import Enum, auto
from pathlib import Path

from mlx import Mlx
from maze_cell import cell_pieces
from maze_loader import Board
from player import Player
from ghost import Blinky, Pinky, Inky, Clyde
from entity import Entity
from highscores import load_highscores, save_highscore
from level_rules import get_level_rules
from constants import (
    CELL_PX, CELL_TILES, DEATH_DURATION, DEATH_FRAMES, DOT, FILLED, KEY_DOWN,
    KEY_ESC, KEY_LEFT, KEY_PALETTE, KEY_UP, BLUE, KEY_SPACE, LOGO_FILE,
    CHAR_PX, FONT_CHARS, MENU_ITEMS, MAZE_CELL_PX, MAZE_SHEET_FILE,
    MAZE_SHEET_TILE_AND_GAP, MAZE_SHEET_X0, MAZE_TILE_SIZE, POWER, SCALE,
    SPRITE_SHEET_FILE, SPRITE_SHEET_X0, SPRITE_SIZE, WHITE, KEY_ARROW,
    KEY_ARROW_DIR, HUD_PX, READY_FILE, GHOST_DIGITS_FILE, DIGIT_WIDTHS, DIGIT_STEP,
    FIGURES, FRAME_TIME, MAX_DT, POINTS_TIME, READY_TIME, FONT_FILE,
    FONT_WHITE, FONT_YELLOW, KEY_ENTER, HELP_LINES, KEY_BACKSPACE, MAX_NAME,
    FLASH_STEP, FLASH_TIME, MIN_EDIBLE_TIME, MAX_HUD_FRUITS, FRUIT_DIGITS_FILE
)


class Phase(Enum):
    PLAYING = auto()
    DYING = auto()


class State(Enum):
    MENU = auto()
    GAME = auto()
    SCORES = auto()
    HELP = auto()
    GAMEOVER = auto()


class Image:
    def __init__(self, m: Mlx, mlx_ptr: int, ptr: int,
                 width: int, height: int) -> None:

        self.m, self.mlx, self.ptr = m, mlx_ptr, ptr
        self.width, self.height = width, height

        self.pixels, self.bpp, self.size_line, self.fmt = (
            m.mlx_get_data_addr(ptr)
        )
        self.alpha_idx = 3 if self.fmt == 0 else 0

    @classmethod
    def new(cls, m: Mlx, mlx_ptr: int, width: int, height: int) -> 'Image':
        ptr = m.mlx_new_image(mlx_ptr, width, height)
        if ptr is None:
            raise RuntimeError("failed to create image")
        return cls(m, mlx_ptr, ptr, width, height)

    @classmethod
    def load_png(cls, m: Mlx, mlx_ptr: int, path: Path) -> 'Image':
        ptr, w, h = m.mlx_png_file_to_image(mlx_ptr, str(path))
        if ptr is None:
            raise RuntimeError(f"failed to load png at {path}")
        return cls(m, mlx_ptr, ptr, w, h)

    @classmethod
    def load_xpm(cls, m: Mlx, mlx_ptr: int, path: Path) -> 'Image':
        ptr, w, h = m.mlx_xpm_file_to_image(mlx_ptr, str(path))
        if ptr is None:
            raise RuntimeError(f"failed to load xpm at {path}")
        return cls(m, mlx_ptr, ptr, w, h)

    def destroy(self) -> None:
        self.m.mlx_destroy_image(self.mlx, self.ptr)


def bytes_to_rgb(color_bytes: memoryview, fmt: int) -> tuple[int, int, int]:
    b1 = color_bytes[0]
    b2 = color_bytes[1]
    b3 = color_bytes[2]
    b4 = color_bytes[3]

    return (b3, b2, b1) if fmt == 0 else (b2, b3, b4)


def paste(dst: Image, rows: list[bytes], x: int, y: int) -> None:
    """Copy a cut tile into dst, with its top-left pixel at (x, y)."""
    for r, data in enumerate(rows):
        d = (y + r) * dst.size_line + x * 4
        dst.pixels[d: d + len(data)] = data


def paste_sprite(dst: Image, rows: list[bytes], x: int, y: int) -> None:
    """Like paste(), but black pixels are transparent."""
    for r, data in enumerate(rows):
        d = (y + r) * dst.size_line + x * 4
        for i in range(0, len(data), 4):
            if data[i:i + 3] != b"\x00\x00\x00":
                dst.pixels[d + i:d + i + 4] = data[i:i + 4]


class Animation:
    """Play a sequence of sprites once, driven by elapsed time."""

    def __init__(self, frame_count: int, frame_duration: float) -> None:
        self.frame_count = frame_count
        self.frame_duration = frame_duration  # seconds per sprite
        self.elapsed = 0.0

    def reset(self) -> None:
        self.elapsed = 0.0

    def update(self, dt: float) -> None:
        self.elapsed += dt

    @property
    def done(self) -> bool:
        return self.elapsed >= self.frame_count * self.frame_duration

    @property
    def index(self) -> int:
        return min(int(self.elapsed / self.frame_duration),
                   self.frame_count - 1)


class TileSheet:
    def __init__(self, maze_sheet: Image, sprite_sheet: Image) -> None:
        self.m_sheet = maze_sheet
        self.s_sheet = sprite_sheet
        self.maze_cache: dict[tuple[int, int], list[bytes]] = {}
        self.sprite_cache: dict[tuple[int, int], list[bytes]] = {}

    def get_tile(self, row: int, col: int, sheet: int) -> list[bytes]:
        if sheet == 1:
            return self._sprite_tile(row, col)
        return self._maze_tile(row, col)

    def _maze_tile(self, row: int, col: int) -> list[bytes]:
        if (row, col) not in self.maze_cache:
            self.maze_cache[(row, col)] = self.cut_maze_tile(row, col)
        return self.maze_cache[(row, col)]

    def cut_maze_tile(self, row: int, col: int) -> list[bytes]:
        sheet_x = MAZE_SHEET_X0 + col * MAZE_SHEET_TILE_AND_GAP   # top-left px
        sheet_y = row * MAZE_SHEET_TILE_AND_GAP
        rows: list[bytes] = []
        for r in range(MAZE_TILE_SIZE):
            s = (sheet_y + r) * self.m_sheet.size_line + sheet_x * 4
            src = bytes(self.m_sheet.pixels[s:s + MAZE_TILE_SIZE * 4])
            # widen width, repeat every 4-byte pixel SCALE times
            wide = b"".join(
                src[i:i + 4] * SCALE
                for i in range(0, MAZE_TILE_SIZE * 4, 4))
            rows.extend([wide] * SCALE)    # widen height every row SCALE times
        return rows

    def _sprite_tile(self, row: int, col: int) -> list[bytes]:
        if (row, col) not in self.sprite_cache:
            self.sprite_cache[(row, col)] = self.cut_sprite_tile(row, col)
        return self.sprite_cache[(row, col)]

    def cut_sprite_tile(self, row: int, col: int) -> list[bytes]:
        sheet_x = SPRITE_SHEET_X0 + col * SPRITE_SIZE
        sheet_y = row * SPRITE_SIZE
        rows: list[bytes] = []
        for r in range(SPRITE_SIZE):
            s = (sheet_y + r) * self.s_sheet.size_line + sheet_x * 4
            src = bytes(self.s_sheet.pixels[s:s + SPRITE_SIZE * 4])
            wide = b"".join(
                src[i:i + 4] * SCALE for i in range(0, SPRITE_SIZE * 4, 4))
            rows.extend([wide] * SCALE)
        return rows


class Renderer:
    def __init__(self, m: Mlx, mlx_ptr: int, maze_size: tuple[int, int]
                 ) -> None:
        self.maze_sheet = Image.load_png(m, mlx_ptr, MAZE_SHEET_FILE)
        self.sprite_sheet = Image.load_png(m, mlx_ptr, SPRITE_SHEET_FILE)
        self.tiles = TileSheet(self.maze_sheet, self.sprite_sheet)
        self.screen = Image.new(m, mlx_ptr, maze_size[0], maze_size[1])
        self.palette = BLUE
        self.background: dict[int, bytes] = {}
        self.ready_img = Image.load_xpm(m, mlx_ptr, READY_FILE)
        self.ready: list[bytes] = self.scale_ready(self.ready_img)
        self.ghost_digits_img = Image.load_xpm(m, mlx_ptr, GHOST_DIGITS_FILE)
        self.ghost_digits: list[bytes] = self.scale_ready(self.ghost_digits_img)
        self.fruit_digits_img = Image.load_xpm(m, mlx_ptr, FRUIT_DIGITS_FILE)
        self.fruit_digits: list[bytes] = self.scale_ready(self.fruit_digits_img)
        self.font_img = Image.load_xpm(m, mlx_ptr, FONT_FILE)
        self.font: list[bytes] = self.scale_ready(self.font_img)
        self.logo_img = Image.load_png(m, mlx_ptr, LOGO_FILE)
        self.maze_x: int = 0   # left margin to center different maze sizes
        self.maze_h: int = 0   # maze height in pixels

    def scale_ready(self, img: Image) -> list[bytes]:
        scaled: list[bytes] = []
        for r in range(img.height):
            s = r * img.size_line
            src = bytes(img.pixels[s:s + img.width * 4])
            wide = b"".join(
                src[i:i + 4] * SCALE
                for i in range(0, len(src), 4)
            )
            scaled.extend([wide] * SCALE)
        return scaled

    def clear(self) -> None:
        black = bytearray(4)
        black[self.screen.alpha_idx] = 255
        self.screen.pixels[:] = bytes(black) * (len(self.screen.pixels) // 4)

    def build(self, board: Board) -> None:
        start = time.monotonic()
        self.maze_x = (self.screen.width - board.width * MAZE_CELL_PX) // 2
        self.maze_h = board.height * MAZE_CELL_PX
        black = bytearray(4)
        black[self.screen.alpha_idx] = 255
        self.screen.pixels[:] = bytes(black) * (len(self.screen.pixels) // 4)
        for palette in FILLED, BLUE, WHITE:
            self.background[palette] = self.make_palette(board, palette)
        print(f"maze backgrounds created in {time.monotonic() - start:.3f} s")

    def make_palette(self, board: Board, palette: int) -> bytes:
        """Paste the 3x3 tiles of every maze cell, then keep a copy."""
        for y, line in enumerate(board.maze_gen.maze):
            for x, cell in enumerate(line):
                pieces = cell_pieces(cell, x, y)
                for ty in range(CELL_TILES):
                    for tx in range(CELL_TILES):
                        row, col = pieces[ty][tx]
                        tile = self.tiles.get_tile(row + palette, col, sheet=0)
                        paste(self.screen, tile,
                              self.maze_x + (x * CELL_TILES + tx) * CELL_PX,
                              (y * CELL_TILES + ty) * CELL_PX + HUD_PX)
        return bytes(self.screen.pixels)

    def draw_pac_dots(self, board: Board) -> None:
        for tx, ty in board.pacgums:
            row, col = DOT
            tile = self.tiles.get_tile(row + self.palette, col, sheet=0)
            paste(self.screen, tile, self.maze_x + tx * CELL_PX,
                  ty * CELL_PX + HUD_PX)

    def draw_super_pac_dots(self, board: Board) -> None:
        for tx, ty in board.superpacgum:
            row, col = POWER
            tile = self.tiles.get_tile(row + self.palette, col, sheet=0)
            paste(self.screen, tile, self.maze_x + tx * CELL_PX,
                  ty * CELL_PX + HUD_PX)

    def draw_figures(self, entities: list[Entity], phase: Phase,
                     death_i: int) -> None:
        offset = (CELL_PX - SPRITE_SIZE * SCALE) // 2
        for e in entities:
            cx, cy = e.position
            if phase is Phase.DYING and isinstance(e, Player):
                r, c = FIGURES["pac"]["dead"][death_i]
            else:
                r, c = e.sprite()
            tile = self.tiles.get_tile(r, c, sheet=1)
            paste_sprite(self.screen, tile,
                         self.maze_x + round(cx * CELL_PX) + offset,
                         round(cy * CELL_PX + HUD_PX) + offset)

    def draw_fruit(self, name: str, location: tuple[int, int]) -> None:
        offset = (CELL_PX - SPRITE_SIZE * SCALE) // 2
        row, col = FIGURES["fruits"][name][0]
        tile = self.tiles.get_tile(row, col, sheet=1)
        paste_sprite(self.screen, tile, self.maze_x + location[0] * CELL_PX + offset,
                     location[1] * CELL_PX + HUD_PX + offset)

    def draw_points(self, points: int, point_type: str,
                    location: tuple[int, int]) -> None:
        digits = self.ghost_digits if point_type == "ghost" else self.fruit_digits
        numbers = [int(c) for c in str(points)]
        width = (sum(DIGIT_WIDTHS[n] + 1 for n in numbers) - 1) * SCALE
        x = self.maze_x + location[0] * CELL_PX + (CELL_PX - width) // 2
        x = max(0, min(x, self.screen.width - width))
        y = (location[1] * CELL_PX + HUD_PX
             + (CELL_PX - len(digits)) // 2)
        for n in numbers:
            start = n * DIGIT_STEP * SCALE * 4
            end = start + DIGIT_WIDTHS[n] * SCALE * 4
            paste_sprite(self.screen,
                         [row[start:end] for row in digits], x, y)
            x += (DIGIT_WIDTHS[n] + 1) * SCALE

    def draw_ready(self) -> None:
        x = (self.screen.width - self.ready_img.width * SCALE) // 2
        y = (self.maze_h + HUD_PX - len(self.ready)) // 2
        paste_sprite(self.screen, self.ready, x, y)

    def draw_lives(self, lives: int) -> None:
        size = SPRITE_SIZE * SCALE
        row, col = FIGURES["pac"]["left"][1]
        tile = self.tiles.get_tile(row, col, sheet=1)
        y = self.screen.height - HUD_PX + (HUD_PX - size) // 2
        for i in range(min(lives, 5)):
            x = 4 + i * (size + 4)
            paste_sprite(self.screen, tile, x, y)

    def draw_fruit_history(self, names: list[str]) -> None:
        size = SPRITE_SIZE * SCALE
        gap = 2
        right = self.screen.width - 4
        y = self.screen.height - HUD_PX + (HUD_PX - size) // 2
        text_end = (self.screen.width + len("LEVEL 10") * CHAR_PX) // 2
        fit = min(MAX_HUD_FRUITS, (right - text_end + gap) // (size + gap))

        for i, n in enumerate(reversed(names[-fit:])):
            row, col = FIGURES["fruits"][n][0]
            tile = self.tiles.get_tile(row, col, sheet=1)
            x = right - size - i * (size + gap)
            paste_sprite(self.screen, tile, x, y)

    def draw_text(self, text: str, y: int, color: int = FONT_WHITE,
                  x: int | None = None) -> None:
        if x is None:                # no x means center the text on the screen
            x = (self.screen.width - len(text) * CHAR_PX) // 2
        top = color * CHAR_PX
        for char in text:
            if char in FONT_CHARS:
                start = FONT_CHARS.index(char) * CHAR_PX * 4
                end = start + CHAR_PX * 4
                tile = [row[start:end] for row in self.font[top:top + CHAR_PX]]
                paste(self.screen, tile, x, y)
            x += CHAR_PX

    def draw_hud(self, score: int, high_score: int, time_left: int,
                 level: int, paused: bool) -> None:
        top = 1 * SCALE
        right = self.screen.width - 10
        bottom = self.screen.height - HUD_PX + (HUD_PX - CHAR_PX) // 2

        # top left
        self.draw_text("1UP", top, x=10 + 3 * CHAR_PX)
        self.draw_text(f"{score:02d}".rjust(6), 10 * SCALE, x=10)
        # top centre
        self.draw_text("HIGH SCORE", top)
        self.draw_text(f"{high_score:02d}".rjust(6), 10 * SCALE)
        # top right
        self.draw_text("TIME", top, x=right - 4 * CHAR_PX)
        self.draw_text(str(time_left).rjust(4), 10 * SCALE,
                       x=right - 4 * CHAR_PX)
        # bottom
        self.draw_text(f"LEVEL {level}", bottom)
        if paused:
            self.draw_text("PAUSED", bottom, FONT_YELLOW,
                           x=right - 6 * CHAR_PX)

    def draw_logo(self, y: int) -> None:
        img = self.logo_img
        size = img.width * 4
        rows = [bytes(img.pixels[r * img.size_line: r * img.size_line + size])
                for r in range(img.height)]
        paste(self.screen, rows, (self.screen.width - img.width) // 2, y)

    def draw_menu(self, selected: int) -> None:
        self.clear()
        self.draw_logo(80)
        for i, item in enumerate(MENU_ITEMS):
            color = FONT_YELLOW if i == selected else FONT_WHITE
            self.draw_text(item, 280 + i * 50, color)

    def draw_page(self, title: str, lines: list[str]) -> None:
        self.clear()
        self.draw_text(title, 60, FONT_YELLOW)
        for i, line in enumerate(lines):
            self.draw_text(line, 130 + i * 35)
        self.draw_text("ESC - BACK", self.screen.height - 50, FONT_YELLOW)

    def draw_gameover(self, name: str, score: int, won: bool) -> None:
        self.clear()
        self.draw_text("YOU WIN" if won else "GAME OVER", 100, FONT_YELLOW)
        self.draw_text(f"SCORE {score:06d}", 170)
        self.draw_text("TYPE YOUR NAME", 260)
        self.draw_text(name.ljust(MAX_NAME, "-"), 310, FONT_YELLOW)
        self.draw_text("ENTER - SAVE", 400)
        self.draw_text("ESC - SKIP", 435)


class App:
    def __init__(self, cfg: dict, rules: dict) -> None:
        self.cfg = cfg
        self.rules = rules
        self.levels: list[dict] = cfg["levels"]
        self.board = Board(width=self.levels[0]["width"],
                           height=self.levels[0]["height"],
                           seed=cfg["seed"])
        self.m = Mlx()
        self.mlx = self.m.mlx_init()
        if self.mlx is None:
            sys.exit("mlx_init() failed")

        # the window has to fit the biggest level
        max_width = max(lv["width"] for lv in self.levels)
        max_height = max(lv["height"] for lv in self.levels)
        self.maze_size: tuple[int, int] = (
            max_width * MAZE_CELL_PX, max_height * MAZE_CELL_PX + HUD_PX * 2)
        self.win = self.m.mlx_new_window(self.mlx, self.maze_size[0],
                                         self.maze_size[1], "PacMan")
        if self.win is None:
            sys.exit("mlx_new_window() failed")
        self.view = Renderer(self.m, self.mlx, self.maze_size)
        self.view.build(self.board)

        self.p = Player("New Player", self.board.entry, cfg["lives"])
        self.blinky = Blinky((1, 1))
        self.ghosts = [
            Pinky((1, 1)),
            self.blinky,
            Inky((1, 1)),
            Clyde((1, 1))
        ]
        self.entities: list[Entity] = []
        self.entities.append(self.p)
        self.entities.extend(self.ghosts)
        self.player_name = ""
        self.score = 0
        self.level = 0
        self.time_left = float(cfg["level_max_time"])
        self.edible_left: float = 0.0   # seconds ghosts stay edible
        self.game_won = False
        self.cheat_mode: bool = False
        self.invencible = False
        self.freeze_ghosts = False
        self.pressed: set[int] = set()
        self.last_arrow_pressed = KEY_LEFT
        self.last_time = time.monotonic()
        self.ready_left: float = READY_TIME
        self.running = True
        self.paused = False
        self.fps: float = 0.0
        self.mode: int = 0
        self.mode_step: int = 0
        self.mode_left: float = 0.0
        self.fruits_shown: int = 0
        self.fruit_left: float = 0.0
        self.fruits_names: list[str] = []
        self.ghosts_eaten: int = 0
        self.point_type: str = ""
        self.point_sprite: int = 0
        self.points_left: float = 0.0
        self.points_loc: tuple[int, int] = (0, 0)
        self.phase: Phase = Phase.PLAYING
        self.p_death: Animation = Animation(DEATH_FRAMES,
                                            DEATH_DURATION / DEATH_FRAMES)
        self.state: State = State.MENU
        self.selected = 0
        self.score_lines: list[str] = []
        self.highscore: int = 0
        self.level_rules: dict = get_level_rules(self.rules, self.level)
        self.set_home_and_target_tiles()
        self.respawn()

    def open_scores(self) -> None:
        scores = load_highscores(
            Path("highscores/" + self.cfg["highscore_filename"])
        )
        self.score_lines = [
            f"{i:2}. {name[:10].upper():<10} {score:06d}"
            for i, (name, score) in enumerate(scores, start=1)
        ]
        if not self.score_lines:
            self.score_lines = ["NO SCORES YET"]
        self.state = State.SCORES

    def draw_menu_screens(self) -> None:
        screen = self.view.screen
        self.m.mlx_sync(self.mlx, self.m.SYNC_IMAGE_WRITABLE, screen.ptr)
        if self.state is State.MENU:
            self.view.draw_menu(self.selected)
        elif self.state is State.SCORES:
            self.view.draw_page("HIGHSCORES", self.score_lines)
        elif self.state is State.HELP:
            self.view.draw_page("INSTRUCTIONS", HELP_LINES)
        elif self.state is State.GAMEOVER:
            self.view.draw_gameover(self.player_name, self.score,
                                    self.game_won)
        self.m.mlx_put_image_to_window(self.mlx, self.win, screen.ptr, 0, 0)

    def new_game(self) -> None:
        self.score = 0
        scores = load_highscores(
            Path("highscores/" + self.cfg["highscore_filename"])
        )
        self.highscore = scores[0][1] if scores else 0
        self.p.lives = self.cfg["lives"]
        self.point_sprite = 0
        self.point_type = ""
        self.last_arrow_pressed = KEY_LEFT
        self.game_won = False
        self.paused = False
        self.running = True
        self.level = 0
        self.next_level()
        self.state = State.GAME

    def is_flashing(self) -> bool:
        if self.edible_left == 0 or self.edible_left > FLASH_TIME:
            return False
        # 0.2 second steps, even = white, odd = normal
        return int(self.edible_left / FLASH_STEP) % 2 == 0

    def respawn(self) -> None:
        self.ghosts_eaten = 0
        self.edible_left = 0.0
        self.fruit_left = 0.0
        for e in self.entities:
            e.respawn()
        self.ready_left = READY_TIME
        self.phase = Phase.PLAYING
        self.p_death.reset()
        self.start_schedule()

    def start_schedule(self) -> None:
        self.mode_step = 0
        self.mode = 1
        self.mode_left = float(self.level_rules["mode_seconds"][0])

    def next_mode(self) -> None:
        """swap scatter and chase then chase forever"""
        self.mode_step += 1
        seconds = self.level_rules["mode_seconds"]
        if self.mode_step < len(seconds):
            self.mode = 1 if self.mode_step % 2 == 0 else 0
            self.mode_left = float(seconds[self.mode_step])
        else:
            self.mode = 0
            self.mode_left = float("inf")

    def set_home_and_target_tiles(self) -> None:
        """Set the start tiles and ghost corners for the current maze size."""
        left, top = 1, 1
        right = (self.board.width - 1) * CELL_TILES + 1
        bottom = (self.board.height - 1) * CELL_TILES + 1

        self.p.home = self.board.entry

        pinky, blinky, inky, clyde = self.ghosts
        pinky.home, pinky.target = (left, top), (left, top - 1)
        blinky.home, blinky.target = (right, top), (right, top - 1)
        inky.home, inky.target = (left, bottom), (right, bottom + 1)
        clyde.home, clyde.target = (right, bottom), (left, bottom + 1)

    def set_speeds(self) -> None:
        full = self.rules["full_speed"]
        self.p.speed = full * self.level_rules["pacman_speed"] / 100
        self.p.cur_speed = self.p.speed
        for g in self.ghosts:
            g.speed = full * self.level_rules["ghost_speed"] / 100
            g.cur_speed = g.speed

    def update_elroy(self) -> None:
        dots_left = len(self.board.pacgums) + len(self.board.superpacgum)
        percent_left = dots_left / self.board.total_gums * 100
        limit = self.level_rules["elroy_percent"]

        nitro = 0
        if percent_left <= limit / 2:
            nitro = self.rules["elroy_boost"] * 2
        elif percent_left <= limit:
            nitro = self.rules["elroy_boost"]
        self.blinky.elroy = nitro > 0
        percent = self.level_rules["ghost_speed"] + nitro
        self.blinky.speed = self.rules["full_speed"] * percent / 100

    def update_fruits(self, dt: float) -> None:
        self.fruit_left = max(0.0, self.fruit_left - dt)

        dots_left = len(self.board.pacgums) + len(self.board.superpacgum)
        total = self.board.total_gums
        percent_eaten = (total - dots_left) / total * 100
        triggers = self.rules["fruit_triggers"]
        if (self.fruits_shown < len(triggers)
                and percent_eaten >= triggers[self.fruits_shown]):
            self.fruits_shown += 1
            self.fruit_left = float(self.rules["fruit_seconds"])

        if self.fruit_left > 0 and self.p.location == self.board.entry:
            points = self.level_rules["fruit_points"]
            self.score += points
            self.point_sprite = points
            self.point_type = "fruit"
            self.points_loc = self.board.entry
            self.points_left = POINTS_TIME
            self.fruit_left = 0.0

    def next_level(self) -> None:
        self.level += 1
        self.level_rules = get_level_rules(self.rules, self.level - 1)
        self.fruits_shown = 0
        self.fruits_names = [
            get_level_rules(self.rules, i)["fruit"]
            for i in range(self.level)
        ]
        size = self.levels[self.level - 1]
        self.board = Board(width=size["width"], height=size["height"],
                           seed=self.cfg["seed"] + self.level - 1)
        self.m.mlx_sync(self.mlx, self.m.SYNC_IMAGE_WRITABLE,
                        self.view.screen.ptr)

        self.view.build(self.board)
        self.time_left = float(self.cfg["level_max_time"])
        self.edible_left = 0.0
        self.set_speeds()
        self.set_home_and_target_tiles()
        self.respawn()

    def game_over(self) -> None:
        self.running = False
        self.player_name = ""
        self.state = State.GAMEOVER

    def ghost_point_combo(self) -> int:
        combo = self.rules["ghost_combo"]
        points: int = self.cfg["points_per_ghost"] * combo[self.ghosts_eaten]
        return points

    def palette(self, palette: int) -> None:
        self.view.palette = palette

    def on_press(self, keycode: int, _param: object) -> None:
        if self.state is State.MENU:
            self.menu_key(keycode)
        elif keycode == KEY_ESC:
            self.state = State.MENU
        elif self.state is State.GAMEOVER:
            self.gameover_key(keycode)
        elif self.state is not State.GAME:
            return
        # elif keycode == ord("d"):
            # self.world.kill_pac()
        elif keycode == KEY_SPACE:
            self.paused = not self.paused
            self.running = not self.paused
        elif keycode in KEY_ARROW:
            self.last_arrow_pressed = keycode
        elif keycode in KEY_PALETTE:
            self.palette(KEY_PALETTE[keycode])
        elif keycode == ord("p"):
            self.cheat_mode = not self.cheat_mode
        elif self.cheat_mode and keycode == ord("z"):
            self.invencible = not self.invencible
        elif self.cheat_mode and keycode == ord("x"):
            self.board.pacgums.clear()
            self.board.superpacgum.clear()
        elif self.cheat_mode and keycode == ord("c"):
            self.freeze_ghosts = not self.freeze_ghosts
        self.pressed.add(keycode)

    def menu_key(self, keycode: int) -> None:
        if keycode == KEY_UP:
            self.selected = (self.selected - 1) % len(MENU_ITEMS)
        elif keycode == KEY_DOWN:
            self.selected = (self.selected + 1) % len(MENU_ITEMS)
        elif keycode == KEY_ESC:
            self.m.mlx_loop_exit(self.mlx)
        elif keycode == KEY_ENTER:
            item = MENU_ITEMS[self.selected]
            if item == "START GAME":
                self.new_game()
            elif item == "VIEW HIGHSCORES":
                self.open_scores()
            elif item == "INSTRUCTIONS":
                self.state = State.HELP
            elif item == "EXIT":
                self.m.mlx_loop_exit(self.mlx)

    def gameover_key(self, keycode: int) -> None:
        if keycode == KEY_ENTER:
            if self.player_name:
                save_highscore(
                    Path("highscores/" + self.cfg["highscore_filename"]),
                    self.player_name, self.score
                )
                self.open_scores()
        elif keycode == KEY_BACKSPACE:
            self.player_name = self.player_name[:-1]
        elif keycode < 128 and len(self.player_name) < MAX_NAME:
            char = chr(keycode).upper()
            if char.isalnum():
                self.player_name += char

    def on_release(self, keycode: int, _param: object) -> None:
        self.pressed.discard(keycode)

    def on_close(self, _param: object) -> None:
        self.m.mlx_loop_exit(self.mlx)

    def frame(self, _param: object) -> None:
        now = time.monotonic()
        dt = min((now - self.last_time), MAX_DT)
        self.last_time = now

        if self.state is not State.GAME:
            self.draw_menu_screens()
            time.sleep(max(0.0, FRAME_TIME - (time.monotonic() - now)))
            return

        if self.running:
            self.update(dt)

        screen = self.view.screen
        self.m.mlx_sync(self.mlx, self.m.SYNC_IMAGE_WRITABLE, screen.ptr)
        flashing = self.is_flashing()
        for g in self.ghosts:
            g.flashing = flashing
        maze_color = WHITE if flashing else self.view.palette
        screen.pixels[:] = self.view.background[maze_color]

        self.view.draw_pac_dots(self.board)
        self.view.draw_super_pac_dots(self.board)
        if self.point_sprite > 0:
            self.view.draw_points(self.point_sprite, self.point_type,
                                  self.points_loc)
        if self.fruit_left > 0:
            self.view.draw_fruit(self.level_rules["fruit"], self.board.entry)

        figures: list[Entity] = []
        if self.phase is Phase.DYING:
            figures.append(self.p)
        elif self.point_sprite > 0:
            figures.extend(self.ghosts)
        else:
            figures.extend(self.entities)
        self.view.draw_figures(figures, self.phase, self.p_death.index)
        self.view.draw_lives(self.p.lives)
        self.view.draw_fruit_history(self.fruits_names)
        if self.ready_left > 0 and not self.paused:
            self.view.draw_ready()
        self.view.draw_hud(self.score, max(self.score, self.highscore),
                           int(self.time_left), self.level, self.paused)

        self.m.mlx_put_image_to_window(self.mlx, self.win, screen.ptr, 0, 0)
        time.sleep(max(0.0, FRAME_TIME - (time.monotonic() - now)))

    def update(self, dt: float) -> None:
        if self.phase is Phase.DYING:
            self.p_death.update(dt)
            if self.p_death.done:
                if self.p.lives < 1:
                    self.game_over()
                else:
                    self.respawn()
            return
        if self.ready_left > 0:
            self.ready_left = max(0.0, self.ready_left - dt)
            return
        if self.point_sprite > 0:
            self.points_left = max(0.0, self.points_left - dt)
            if self.points_left == 0:
                self.point_sprite = 0
            return
        b = self.board
        if len(b.pacgums) == 0 and len(b.superpacgum) == 0:
            if self.level < len(self.levels):
                self.next_level()
            else:
                self.game_won = True
                self.game_over()
            return
        self.time_left = max(0.0, self.time_left - dt)
        if self.time_left == 0:
            self.game_over()
            return
        # ------- player movement -------
        new_dir = KEY_ARROW_DIR[self.last_arrow_pressed]
        if self.p.can_move(new_dir, b):
            self.p.move(new_dir, b)
        else:
            self.p.move(self.p.last_direction, b)
        self.p.update(dt)
        eat = self.board.eat(self.p.location)
        if eat == 1:
            self.score += self.cfg["points_per_pacgum"]
        elif eat == 2:
            self.ghosts_eaten = 0
            base = self.cfg["edible_duration"] / 1000   # ms to s
            change = self.level_rules["edible_change"]
            self.edible_left = max(MIN_EDIBLE_TIME, base + change)
            for ghost in self.ghosts:
                if not ghost.dead:
                    ghost.edible = True
            self.score += self.cfg["points_per_super_pacgum"]
        self.update_elroy()
        self.update_fruits(dt)
        if not self.freeze_ghosts:
            if self.edible_left == 0:
                self.mode_left = max(0.0, self.mode_left - dt)
                if self.mode_left == 0:
                    self.next_mode()
            for ghost in self.ghosts:
                if ghost.dead:
                    ghost.ghost_of_the_ghost(dt)
                    continue
                if ghost.direction is None:     # only decide when on a tile
                    ghost.move(
                        ghost.decide_direction(self.mode, self.p.location, b),
                        b)
                ghost.update(dt)
        self.edible_left = max(0.0, self.edible_left - dt)
        if self.edible_left == 0:
            for ghost in self.ghosts:
                ghost.edible = False
        for ghost in self.ghosts:
            if ghost.dead:
                continue
            px, py = self.p.position
            gx, gy = ghost.position
            if abs(px - gx) + abs(py - gy) < 0.5:
                if not ghost.edible:
                    if not self.invencible:
                        self.p.lives -= 1
                        self.phase = Phase.DYING
                        return
                else:
                    points = self.ghost_point_combo()
                    self.ghosts_eaten += 1
                    self.score += points
                    self.point_sprite = points
                    self.point_type = "ghost"
                    self.points_loc = self.p.location
                    self.points_left = POINTS_TIME
                    ghost.die()

    def run(self) -> int:
        self.palette(BLUE)
        self.m.mlx_do_key_autorepeatoff(self.mlx)
        self.m.mlx_hook(self.win, 2, 1, self.on_press, None)
        self.m.mlx_hook(self.win, 3, 2, self.on_release, None)
        self.m.mlx_hook(self.win, 33, 0, self.on_close, None)
        self.m.mlx_loop_hook(self.mlx, self.frame, None)
        self.m.mlx_loop(self.mlx)
        self.m.mlx_do_key_autorepeaton(self.mlx)
        for img in (self.view.maze_sheet, self.view.sprite_sheet,
                    self.view.screen, self.view.ready_img,
                    self.view.ghost_digits_img, self.view.font_img,
                    self.view.logo_img, self.view.fruit_digits_img):
            img.destroy()
        self.m.mlx_destroy_window(self.mlx, self.win)
        self.m.mlx_release(self.mlx)
        return 0
